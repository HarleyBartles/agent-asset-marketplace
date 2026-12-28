from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import run  # noqa: E402


def test_python312_command_matches_wrapper_candidate_order_on_posix(monkeypatch) -> None:
    monkeypatch.setattr(run, "os", SimpleNamespace(name="posix"))
    monkeypatch.setattr(run.shutil, "which", lambda executable: executable in {"py", "python3.12"})
    calls = []

    def valid_only_python312(command: list[str]) -> bool:
        calls.append(command)
        return command == ["python3.12"]

    monkeypatch.setattr(run, "_python_candidate_is_312", valid_only_python312, raising=False)

    assert run._python312_command() == ["python3.12"]
    assert calls == [["py", "-3.12"], ["python3.12"]]


def test_non_312_python_fails_before_expensive_target_work(monkeypatch, capsys) -> None:
    monkeypatch.setattr(run, "_running_python_version", lambda: (3, 15), raising=False)

    def fail_if_target_work_reached(*args, **kwargs):
        raise AssertionError("target work started under an unsupported Python")

    monkeypatch.setattr(run, "_run_steps", fail_if_target_work_reached)

    exit_code = run.main(["inventory", "--check"])

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "Python 3.12" in captured.err
    assert "3.15" in captured.err


def test_python_runtime_checks_exact_and_minimum_requirements(monkeypatch, tmp_path, capsys) -> None:
    (tmp_path / "requirements.txt").write_text(
        "pytest==9.0.3\nPyYAML>=6.0\n",
        encoding="utf-8",
        newline="\n",
    )
    monkeypatch.setattr(run, "ROOT", tmp_path)
    versions = {"pytest": "9.2.0", "PyYAML": "5.9"}
    monkeypatch.setattr(run, "_distribution_version", lambda name: versions.get(name), raising=False)

    exit_code = run.main(["python-runtime", "--check"])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "pytest" in captured.err
    assert "9.2.0" in captured.err
    assert "9.0.3" in captured.err
    assert "PyYAML" in captured.err
    assert "5.9" in captured.err
    assert "6.0" in captured.err


def test_python_runtime_rejects_prereleases_for_exact_and_minimum_requirements(monkeypatch, tmp_path, capsys) -> None:
    (tmp_path / "requirements.txt").write_text(
        "pytest==9.0.3\nPillow>=10.0\n",
        encoding="utf-8",
        newline="\n",
    )
    monkeypatch.setattr(run, "ROOT", tmp_path)
    versions = {"pytest": "9.0.3rc1", "Pillow": "10.0rc1"}
    monkeypatch.setattr(run, "_distribution_version", lambda name: versions.get(name), raising=False)

    exit_code = run.main(["python-runtime", "--check"])

    captured = capsys.readouterr()
    assert exit_code != 0
    assert "pytest" in captured.err
    assert "9.0.3rc1" in captured.err
    assert "Pillow" in captured.err
    assert "10.0rc1" in captured.err


def test_wrong_python_repair_commands_use_the_resolved_python312(monkeypatch, tmp_path, capsys) -> None:
    (tmp_path / "requirements.txt").write_text("pytest==9.0.3\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "_running_python_version", lambda: (3, 15), raising=False)
    monkeypatch.setattr(run, "_python312_command", lambda: ["python312-for-test"], raising=False)
    monkeypatch.setattr(run, "_distribution_version", lambda name: "9.0.3", raising=False)

    runtime_exit = run.main(["python-runtime", "--check"])
    runtime_captured = capsys.readouterr()
    assert runtime_exit != 0
    assert "python312-for-test" in runtime_captured.err

    unrelated_exit = run.main(["inventory", "--check"])
    unrelated_captured = capsys.readouterr()
    assert unrelated_exit == 2
    assert "python312-for-test" in unrelated_captured.err


def test_install_deps_failure_rechecks_python_runtime_not_unsupported_check_mode(monkeypatch) -> None:
    def failing_install(ctx) -> None:
        raise run.ValidationFailure("pip install failed")

    monkeypatch.setitem(run._TASKS, "install-deps", run.Task(apply=(failing_install,)))
    monkeypatch.setattr(run, "_python312_command", lambda: ["python312-for-test"], raising=False)

    with pytest.raises(run.RunnerError) as exc_info:
        run._run_steps(
            "install-deps",
            run._TASKS["install-deps"],
            run._TASKS["install-deps"].apply,
            run.Ctx("apply", None, False),
        )

    message = str(exc_info.value).replace("'", "")
    assert "python-runtime --check" in message
    assert "install-deps --check" not in message


def test_install_deps_is_the_only_bootstrap_exception(monkeypatch, capsys) -> None:
    monkeypatch.setattr(run, "_running_python_version", lambda: (3, 15), raising=False)
    monkeypatch.setattr(run, "_python312_command", lambda: ["python312-for-test"], raising=False)
    calls = []

    def record_run(command, ctx, **kwargs):
        calls.append(command)

    monkeypatch.setattr(run, "_run", record_run)

    install_exit = run.main(["install-deps", "--apply"])

    assert install_exit == 0
    assert calls == [["python312-for-test", "-m", "pip", "install", "-r", "requirements.txt"]]

    def fail_if_target_work_reached(*args, **kwargs):
        raise AssertionError("target work started under an unsupported Python")

    monkeypatch.setattr(run, "_run_steps", fail_if_target_work_reached)
    unrelated_exit = run.main(["inventory", "--check"])
    captured = capsys.readouterr()
    assert unrelated_exit == 2
    assert "Python 3.12" in captured.err
