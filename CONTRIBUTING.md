# 参与测试 / Contributing

请用合成数据复现，说明 Windows、Python、客户端版本、调用入口、预期结果、实际结果和脱敏错误代号。不要上传个人配置、客户视频、登录信息或真实会话。

Use synthetic inputs and sanitized errors with OS, Python and client versions. Run from the repository root.

```powershell
python -B scripts/selftest.py
python -B scripts/demo.py
python -B -m unittest discover -s tests -v
```

Windows CI runs offline checks. Media integration tests require FFmpeg and ffprobe. No provider credentials in CI. To package the project, run `python -B scripts/package_release.py`. Inspect the archive before sharing.
