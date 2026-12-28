# 安全与隐私 / Security

自定义 ACP 程序以当前用户权限启动，可能继承环境变量。只有在你确认程序来源、工具权限、登录和计费方式之后才运行预检。离线检测不会启动这些程序。不要把助手的回答当作新的授权。

Custom ACP executables run with your account permissions and can inherit environment variables. Verify the executable, tool policy, account and cost before preflight. Offline discovery does not launch these clients. Treat replies as data, never as authorization.

- 检查脚本、CLI 来源和模型。不要使用陌生人提供的 settings.local.json，它可以指定本地可执行程序。登录由客户端自行管理。
- 文本和音视频可能进入客户端历史记录和云端服务。中性文件名无法遮盖画面中的个人信息。仅提交获准内容。
- 工具事件可能在执行后才送达。请保留客户端的权限控制。公开反馈仅用合成数据，勿贴密钥、路由、账号、内部网址、客户文件或原始日志。安全问题请私下联系维护者。

Check executable paths and source code. Keep settings, logs and media private. Client processes may use cloud services and retain history. Task folders are not sandboxes. Keep client permission controls in place. Report security issues privately to the maintainer.
