from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parent / "vmware-client.py"
SPEC = importlib.util.spec_from_file_location("vmware_client_test_target", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
VM = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = VM
SPEC.loader.exec_module(VM)


class VmwareClientTests(unittest.TestCase):
    def make_environment(self, root: Path) -> Path:
        environment = VM.PM.load_json(
            SCRIPT.parent.parent / "assets" / "environment-profile.template.json"
        )
        vm = environment["nodes"][0]["provider"]
        vmrun = root / "vmrun.exe"
        gui = root / "vmware.exe"
        vmx = root / "Example.vmx"
        vmrun.write_bytes(b"fixture")
        gui.write_bytes(b"fixture")
        vmx.write_text(
            "\n".join(
                (
                    'displayName = "Example_CentOS_Build"',
                    'guestOS = "centos7-64"',
                    'uuid.bios = "56 4d 00 00 00 00 00 00-00 00 00 00 00 00 00 01"',
                    'ethernet0.generatedAddress = "00:50:56:00:00:01"',
                )
            ),
            encoding="utf-8",
        )
        vm["vmrunPath"] = str(vmrun)
        vm["workstationGuiPath"] = str(gui)
        vm["vm"]["vmxPath"] = str(vmx)
        path = root / "environment.json"
        path.write_text(json.dumps(environment, indent=2) + "\n", encoding="utf-8")
        return path

    def test_normalizes_uuid_and_mac(self) -> None:
        self.assertEqual(
            VM.normalize_uuid("56 4d 00 00-00 00 00 00 00 00 00 00 00 00 00 01"),
            "564d0000000000000000000000000001",
        )
        self.assertEqual(VM.normalize_mac("00:50:56:00:00:01"), "00:50:56:00:00:01")

    def test_parses_static_vmx_identity(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self.make_environment(Path(temporary))
            profile = VM.load_vmware_profile(path)
            identity = VM.vmx_identity(profile)
        self.assertEqual(identity["displayName"], "Example_CentOS_Build")
        self.assertEqual(identity["mac"], "00:50:56:00:00:01")

    def test_rejects_hard_power_capability(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self.make_environment(Path(temporary))
            data = json.loads(path.read_text(encoding="utf-8"))
            data["nodes"][0]["capabilities"].append("hard-stop")
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(SystemExit):
                VM.load_vmware_profile(path)

    def test_ssh_profile_requires_copy_capability(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = self.make_environment(Path(temporary))
            data = json.loads(path.read_text(encoding="utf-8"))
            data["nodes"][1]["capabilities"].remove("copy")
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(SystemExit):
                VM.RC.load_profile(path)

    def test_vmrun_uses_argument_vector_without_shell(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            profile = VM.load_vmware_profile(self.make_environment(Path(temporary)))
            completed = mock.Mock(returncode=0, stdout="Total running VMs: 0\n", stderr="")
            with mock.patch.object(VM.subprocess, "run", return_value=completed) as runner:
                VM.run_vmrun(profile, "list")
            args, kwargs = runner.call_args
            self.assertEqual(args[0][1:4], ["-T", "ws", "list"])
            self.assertNotIn("shell", kwargs)

    def test_local_queue_release_is_owner_safe(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile = VM.load_vmware_profile(self.make_environment(root))
            with mock.patch.dict(os.environ, {"LOCALAPPDATA": str(root / "local")}, clear=False):
                claim = VM.RC.claim_local_queue(profile, "owner-a", wait_seconds=1)
                wrong = VM.RC.release_local_queue(profile, "owner-b")
                self.assertFalse(wrong["released"])
                self.assertTrue(Path(claim["claimPath"]).is_dir())
                right = VM.RC.release_local_queue(profile, "owner-a")
                self.assertTrue(right["released"])

    def test_rejects_ambiguous_vmrun_execution_context(self) -> None:
        ssh = {"host": "192.0.2.10", "port": 22}
        power = {"running": False, "state": "stopped"}
        with mock.patch.object(VM, "ssh_tcp_reachable", return_value=True):
            with self.assertRaises(SystemExit):
                VM.require_power_context_consistency(power, ssh)

    def test_build_scope_is_data_driven(self) -> None:
        args = VM.parse_args(["vm-build", "component-a"])
        self.assertEqual("component-a", args.scope)
        remote = VM.RC.parse_args(["build", "component-a"])
        self.assertEqual("component-a", remote.scope)

    def test_public_provider_never_launches_gui(self) -> None:
        provider = (
            SCRIPT.parent.parent / "assets" / "providers" / "remote-build.sh"
        ).read_text(encoding="utf-8")
        self.assertNotIn("nohup", provider)
        self.assertNotIn("DISPLAY=", provider)
        self.assertNotIn("vmware", provider.lower())


    def test_ssh_preflight_hashes_the_boot_identity(self) -> None:
        boot_id = "18dee80b-a197-41bc-83ed-64fc94d231a5"
        inventory = (
            f"hostname=fixture\nmachine_id=fixture\nboot_id={boot_id}\n"
            "os=Linux\nkernel=fixture\narch=x86_64\nuptime_seconds=1\n"
            "memory_available_mb=64\nroot_use_percent=1\n"
        )
        profile = {"timeouts": {"preflight_seconds": 1}, "identity": {}}
        with (
            mock.patch.object(VM.RC, "run_remote", return_value=VM.RC.CommandResult(0, False, inventory, "")),
            mock.patch.object(VM.RC, "fingerprint", return_value="fixture-key"),
            mock.patch.object(VM.RC, "verify_expected_host_key"),
        ):
            readback = VM.RC.preflight(mock.Mock(), profile)
        self.assertEqual(readback["identity"]["bootIdSha256"], hashlib.sha256(boot_id.encode()).hexdigest())
        self.assertNotIn(boot_id, json.dumps(readback))


    def test_local_queue_mkdir_failure_preserves_the_other_owner(self) -> None:
        profile = {"queue_resource": "fixture", "timeouts": {"queue_wait_seconds": 1}}
        with tempfile.TemporaryDirectory() as temporary, mock.patch.dict(os.environ, {"LOCALAPPDATA": temporary}):
            with redirect_stdout(StringIO()):
                existing = VM.RC.claim_local_queue(profile, "first")
                claim_path = Path(existing["claimPath"])
                mkdir = Path.mkdir

                def deny_claim(path: Path, *args: object, **kwargs: object) -> None:
                    if path == claim_path:
                        raise PermissionError("fixture denied mkdir")
                    mkdir(path, *args, **kwargs)

                with mock.patch.object(Path, "mkdir", deny_claim):
                    with self.assertRaisesRegex(SystemExit, "host queue claim failed"):
                        VM.RC.claim_local_queue(profile, "second")
                self.assertEqual(VM.RC.local_queue_status(profile)["owner"]["runId"], "first")


    def test_ssh_deadline_bounds_open_exec_send_and_continuous_output(self) -> None:
        for phase in ("open", "exec", "write", "output"):
            with self.subTest(phase=phase):
                blocked = threading.Event()
                unblock = threading.Event()
                channel = mock.Mock()
                channel.recv_ready.return_value = True
                channel.recv_stderr_ready.return_value = False
                channel.recv.return_value = b"chunk\n"
                transport = mock.Mock()
                transport.open_session.return_value = channel
                client = mock.Mock()
                client.get_transport.return_value = transport

                def hold(*unused: object, **ignored: object) -> object:
                    blocked.set()
                    unblock.wait(2)
                    return channel if phase == "open" else None

                if phase == "open":
                    transport.open_session.side_effect = hold
                elif phase == "exec":
                    channel.exec_command.side_effect = hold
                elif phase == "write":
                    channel.sendall.side_effect = hold
                else:
                    def repeat_output(_: int) -> bytes:
                        blocked.set()
                        time.sleep(0.005)
                        return b"chunk\n"

                    channel.recv.side_effect = repeat_output
                start = time.monotonic()
                try:
                    outcome = VM.RC.run_remote(client, "fixture", timeout_seconds=0.15, stdin_text="true\n")
                    self.assertTrue(blocked.is_set())
                    self.assertTrue(outcome.timed_out)
                    self.assertFalse(outcome.terminal_observed)
                    self.assertLess(time.monotonic() - start, 1)
                finally:
                    unblock.set()


    def test_interrupted_remote_action_preserves_guest_queue(self) -> None:
        profile = {
            "profile_name": "fixture", "queue_resource": "fixture", "capabilities": {"execute": True},
            "_environment_path": "environment.json",
            "timeouts": {"command_seconds": 60}, "receipt": {"max_age_seconds": 30},
        }
        credential = mock.Mock()
        credential.is_file.return_value = True
        preflight = {"ok": True, "exitCode": 0, "timedOut": False, "identity": {}, "inventory": {}}
        context = {"runId": "fixture", "claim": {}}
        with (
            mock.patch.object(VM.RC, "profile_paths", return_value=(credential, credential)),
            mock.patch.object(VM.RC, "profile_status", return_value={"selectedProfileReady": True}),
            mock.patch.object(VM.RC, "connect_with_key", return_value=mock.Mock()),
            mock.patch.object(VM.RC, "claim_queue", return_value={}),
            mock.patch.object(VM.RC, "preflight", return_value=preflight),
            mock.patch.object(VM.RC, "run_remote", side_effect=KeyboardInterrupt),
            mock.patch.object(VM.RC, "release_queue") as release,
            redirect_stderr(StringIO()),
            redirect_stdout(StringIO()),
        ):
            with self.assertRaises(KeyboardInterrupt):
                VM.RC.build(
                    profile, {"recipeId": "fixture"}, Path("recipe.json"), "guest-script", guest_script=VM.RC.GuestScript("fixture.sh", "true\n", 1),
                    host_queue_context=context,
                )
        release.assert_not_called()
        self.assertTrue(context["remoteQueueRecoveryRequired"])


    def test_queue_status_resolves_binding_without_gui_or_ssh(self) -> None:
        selection = mock.Mock()
        selection.environment_path = Path("environment.json")
        vmware = {"queue_resource": "fixture"}
        with (
            mock.patch.object(VM.PM, "resolve_selection", return_value=selection),
            mock.patch.object(VM, "load_vmware_profile", return_value=vmware),
            mock.patch.object(VM, "paired_status") as pair,
            mock.patch.object(VM.RC, "load_profile") as ssh,
            mock.patch.object(VM.RC, "local_queue_status", return_value={"claimed": False}) as queue,
            redirect_stdout(StringIO()),
        ):
            self.assertEqual(VM.main(["queue-status"]), 0)
        queue.assert_called_once_with(vmware)
        pair.assert_not_called()
        ssh.assert_not_called()

    def test_artifact_and_manifest_paths_are_validated(self) -> None:
        checksum = "a" * 64
        with tempfile.TemporaryDirectory() as temporary:
            manifest = Path(temporary) / "sources.json"
            manifest.write_text(json.dumps({
                "files": [{"path": "/srv/example-client/main.c", "sha256": checksum}],
            }), encoding="utf-8")
            result = VM.RC.load_source_manifest(manifest)
        self.assertIn("verify_source_inputs", result.wrap("true"))
        self.assertIn(result.sha256(), result.wrap("true"))
        self.assertEqual(
            VM.RC.parse_artifact_expectations((f"/srv/example-client/dist/example-client={checksum}",)),
            (("/srv/example-client/dist/example-client", checksum),),
        )
        with self.assertRaises(SystemExit):
            VM.RC.parse_artifact_expectations((f"relative/binary={checksum}",))

    def test_running_vm_reuses_its_power_state(self) -> None:
        output = StringIO()
        profile_path = Path("environment.json")
        recipe_path = Path("recipe.json")
        guest = VM.RC.GuestScript("inspect.sh", "true\n", 1)
        with (
            mock.patch.object(VM, "paired_status", return_value={"selectedProfileReady": True}),
            mock.patch.object(VM, "vmx_identity"),
            mock.patch.object(VM, "power_status", return_value={"running": True}),
            mock.patch.object(VM, "require_power_context_consistency") as probe,
            mock.patch.object(VM, "open_ready_ssh") as readiness,
            mock.patch.object(VM, "request_vm_start") as start,
            mock.patch.object(VM.RC, "claim_local_queue", return_value={}),
            mock.patch.object(VM.RC, "release_local_queue", return_value={"released": True}),
            mock.patch.object(VM.RC, "build", return_value=0) as run,
            redirect_stdout(output),
        ):
            self.assertEqual(VM.build_lifecycle(
                "guest-script", {}, profile_path, {}, profile_path, {"recipeId": "fixture"}, recipe_path,
                guest_script=guest,
            ), 0)
        probe.assert_not_called()
        readiness.assert_not_called()
        start.assert_not_called()
        self.assertIs(run.call_args.kwargs["guest_script"], guest)
        self.assertIn("VM_RUN_LIFECYCLE_AUDIT", output.getvalue())

if __name__ == "__main__":
    unittest.main()
