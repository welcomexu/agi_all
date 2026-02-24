# 日历待办助手

输入一句自然语言文本，即可自动提取日期、时间、优先级并生成待办 JSON。

## 使用方式

```bash
python todo_assistant.py "明天下午3点开项目周会" --pretty
```

示例输出：

```json
{
  "title": "开项目周会",
  "due_date": "2026-01-16",
  "due_time": "15:00",
  "priority": "medium",
  "original_text": "明天下午3点开项目周会"
}
```

## 支持能力（规则解析）

- 日期：今天、明天、后天、`N天后`、`下周X`、`M月D日`
- 时间：`3点`、`15:30`、`下午3点`、`晚上8点`
- 优先级：
  - `high`：包含 `紧急 / 马上 / 尽快 / 今天必须`
  - `low`：包含 `可选 / 有空 / 不急`
  - `medium`：默认

## 运行测试

```bash
python -m unittest -v
```
