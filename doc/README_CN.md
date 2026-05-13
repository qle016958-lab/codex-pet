# codex-pet（中文说明）

[English README](../README.md)

本仓库用于在 **Cursor** 中孵化、校验并打包与 **Codex CLI / 应用** 兼容的自定义数字宠物：8×9 精灵表、`pet.json` 清单，以及完整的 hatch 流水线脚本与 **hatch-pet** 技能说明。

---

## 宠物展示

**JonP**（`jonp`）— Q 版形象：墨镜、笑容、青色 T 恤、手持小咖啡杯（无卡牌、笼子类元素）。

| 预览类型 | 仓库内路径 |
|----------|------------|
| QA 接触表（各行缩略） | [`../runs/hatch-jonp-coffee/qa/contact-sheet.png`](../runs/hatch-jonp-coffee/qa/contact-sheet.png) |
| 已打包精灵表（WebP） | [`../.cursor/pets/jonp/spritesheet.webp`](../.cursor/pets/jonp/spritesheet.webp) |
| 运行产物中的 PNG | [`../runs/hatch-jonp-coffee/final/spritesheet.png`](../runs/hatch-jonp-coffee/final/spritesheet.png) |

![JonP — QA 接触表](../runs/hatch-jonp-coffee/qa/contact-sheet.png)

<img src="../.cursor/pets/jonp/spritesheet.webp" alt="JonP 8×9 精灵表" width="480" />

---

## 宠物列表

当前仓库内已登记 / 可安装的宠物如下（每条对应一个 `pet_id` 与一套展示元数据）：

1. **JonP**（`jonp`）
   - **显示名**：JonP  
   - **一句话描述**：Chibi JonP：墨镜、 grin、青色 T 恤，手持小咖啡杯——不出现卡牌或笼子类元素。  
   - **清单文件**：[`.cursor/pets/jonp/pet.json`](../.cursor/pets/jonp/pet.json)  
   - **精灵表文件名**（契约字段）：`spritesheet.webp`（与 `pet.json` 中 `spritesheetPath` 一致）  
   - **关联 hatch 运行目录**：[runs/hatch-jonp-coffee/](../runs/hatch-jonp-coffee/)（含 `pet_request.json`、提示词、QA 与 `final/` 等）

若之后新增宠物，在 `.cursor/pets/<id>/pet.json` 中维护条目，并同步更新本列表与英文 README 中的 **Pet registry**。

---

## 项目架构

### 总览

```mermaid
flowchart TB
  subgraph skill [Cursor Skill: hatch-pet]
    SKILL[SKILL.md 流程与规范]
    REF[references 契约与 QA]
    SCRIPTS[scripts Python 工具链]
  end
  subgraph run [Hatch 运行目录]
    REQ[pet_request.json]
    PROMPTS[prompts 行提示]
    QA[qa 校验与审阅]
    FINAL[final 精灵表产物]
  end
  subgraph out [输出安装位置]
    REPO_PETS[".cursor/pets/（本仓库示例）"]
    CODEX_HOME["HATCH_PET_HOME / CODEX_HOME / ~/.codex/pets"]
  end
  SKILL --> SCRIPTS
  REF --> SCRIPTS
  SCRIPTS --> run
  run --> FINAL
  FINAL --> REPO_PETS
  FINAL --> CODEX_HOME
```

- **技能与规范**：[`.cursor/skills/hatch-pet/`](../.cursor/skills/hatch-pet/) 内 `SKILL.md` 描述从准备 run、按 `imagegen-jobs.json` 出图、录入到收尾的完整流程；`references/` 存放图集几何、动画行说明与 QA 细则。  
- **一次 hatch 的「运行实例」**：例如 `runs/hatch-jonp-coffee/`，由 `prepare_pet_run.py` 生成结构，运行过程中写入 `prompts/`、`frames/`、`qa/`、`final/` 等。  
- **契约层**：自定义宠物包为「目录名 = pet id」+ `pet.json` + `spritesheet.webp`，尺寸与网格见下文「数据契约摘要」。  
- **仓库根脚本**：[scripts/install_pet_from_run.py](../scripts/install_pet_from_run.py) 读取某次 run 的 `pet_request.json` 与 `final/spritesheet.webp`，调用技能内 `package_custom_pet.py` 完成打包（目标目录由环境变量或参数决定）。

### 目录结构（要点）

| 路径 | 作用 |
|------|------|
| `.cursor/skills/hatch-pet/` | **hatch-pet** 技能：`SKILL.md`、`agents/`、`references/`、`scripts/` |
| `.cursor/skills/hatch-pet/scripts/` | Python 流水线：准备 run、记录出图、合成图集、校验、打包、修单、渲染预览等 |
| `.cursor/pets/<id>/` | 本仓库内示例安装位：`pet.json`（及约定下的 `spritesheet.webp`） |
| `runs/hatch-jonp-coffee/` | 示例完整 hatch 产物与中间文件 |
| `scripts/install_pet_from_run.py` | 从指定 `--run-dir` 将 finalized 精灵表安装为宠物包 |

### 技能内脚本职责

| 脚本 | 职责摘要 |
|------|----------|
| `prepare_pet_run.py` | 创建 run 目录、`pet_request.json`、`imagegen-jobs.json`、行级 prompt 等 |
| `pet_job_status.py` | 查看 run 内各生成任务状态 |
| `record_imagegen_result.py` | 将**位于 run 目录外**的生成图录入任务（含 `--cursor-agent-output`） |
| `generate_pet_images.py` | 在无法接受 Cursor 出图时，可选的 API 图像生成（需 `OPENAI_API_KEY`） |
| `extract_strip_frames.py` | 从条带图抽取帧 |
| `compose_atlas.py` | 将各行合成 8×9 图集 |
| `validate_atlas.py` | 校验图集尺寸与格式 |
| `finalize_pet_run.py` | 收尾：产出 `final/spritesheet.webp`、QA 接触表、校验 JSON、预览视频等 |
| `package_custom_pet.py` | 将校验通过的图集写入目标 `pets/<id>/` 并写入 `pet.json` |
| `derive_running_left_from_running_right.py` | 在合适时由右跑镜像得到左跑 |
| `queue_pet_repairs.py` | 为需修复的行重新排队 |
| `make_contact_sheet.py` / `inspect_frames.py` | QA 接触表与帧检查 |
| `render_animation_videos.py`（及 `.sh`） | 动画预览视频 |

---

## 数据契约摘要

与 Codex 兼容的精灵表与清单约定（完整版见 [codex-pet-contract.md](../.cursor/skills/hatch-pet/references/codex-pet-contract.md)）：

- **图集**：PNG 或 WebP，`1536×1872`，**8 列 × 9 行**，单元格 **192×208**，背景透明，未使用格完全透明。  
- **本地宠物包目录**：`…/pets/<pet-name>/` 下至少包含 `pet.json` 与 `spritesheet.webp`。  
- **`pet.json` 字段**：`id`、`displayName`、`description`、`spritesheetPath`。

---

## 环境变量

| 变量 | 含义 |
|------|------|
| `HATCH_PET_HOME` | 优先于 `CODEX_HOME`：其下的 `pets/` 接收打包结果；指向 `~/.cursor` 时宠物进入 Cursor 约定目录 |
| `CODEX_HOME` | 未设置 `HATCH_PET_HOME` 时的后备根路径 |
| 默认 | 未设置时脚本侧通常回落到用户目录下的 `~/.codex`（与 Codex CLI 默认一致） |

---

## 快速开始：从已有 run 安装宠物

在仓库根目录执行（默认使用 `runs/hatch-jonp-coffee`）：

```powershell
python scripts/install_pet_from_run.py
```

指定其它 run 或输出目录示例：

```powershell
python scripts/install_pet_from_run.py --run-dir "F:\path\to\your\run" --output-dir "F:\path\to\pets\jonp"
```

依赖：**Python 3** 与 **Pillow**（`package_custom_pet.py` 使用 `PIL`）。若尚未安装：

```powershell
pip install pillow
```

从零孵化新宠物请跟随 [SKILL.md](../.cursor/skills/hatch-pet/SKILL.md) 中的「Default workflow」。

---

## 许可

本项目以 **MIT License** 发布，详见仓库根目录 [LICENSE](../LICENSE)。
