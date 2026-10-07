# 维护说明

## 工作位置

主要代码工作区为 `E:\Github\buaa-learning-toolkit`。修改在此目录完成并通过 Git 管理。当前 AI 助手加载的已安装技能来自独立技能目录；仓库里的修改需要明确同步到安装目录后才会成为助手实际使用的版本。同步前比较目标文件并保留原有修改。

## 校验

```powershell
.\.venv\Scripts\python.exe scripts/run_tests.py
.\.venv\Scripts\python.exe scripts/verify_snapshot.py
```

两套测试由 pytest 在独立 Python 进程中运行，覆盖 unittest 类和函数式测试，避免同名校验模块影响另一组件。测试运行器将临时文件和测试用主目录隔离到仓库 work/ 下。测试主要验证本地逻辑；学校平台登录、网络和真实课程页面需要有权限的会话进行实际检查。

快照校验用于确认初始收录来源；后续修改已收录文件时，差异代表相对于该来源的维护改动。保留初始快照便于追溯。

## 提交

```powershell
git status --short
git diff
git add <本次修改的文件>
git diff --cached
git commit -m 'Describe the maintained behavior'
git push
```

保持私有仓库。新增加配置时用示例文件说明字段，个人配置放到忽略目录。提交前检查会话缓存、账号配置、下载材料和个人笔记。

## 依赖与质量门槛

根目录 `requirements.txt` 合并引用两个组件的依赖清单。升级依赖后运行完整测试，并在需要时实际验证登录、提取和课程库维护。

既有技能保持独立入口，保留相邻目录布局。维护流程需继续满足来源证据、转写诊断、笔记校验和当前哈希内容审核等要求。新功能优先增加可验证的本地测试。
