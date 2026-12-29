#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
伴梦考研调剂大数据 CLI（供 Agent Skill 直接调用，零第三方依赖，兼容 Python 3.8+）

环境变量：
  BANMENG_API_KEY   伴梦 API Key（可选，优先于本地密钥文件）
  BANMENG_API_BASE  服务地址，默认 http://api.banmengzx.com（本地联调可设为 http://127.0.0.1）
"""

import argparse
import json
import os
import stat
import sys
import urllib.error
import urllib.request
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

DEFAULT_API_BASE = "http://api.banmengzx.com"
KEY_FILE = Path.home() / ".banmeng_adjust_key"


def get_api_base() -> str:
    return os.environ.get("BANMENG_API_BASE", DEFAULT_API_BASE).strip().rstrip("/")


def mask_key(key: str) -> str:
    if not key or len(key) < 12:
        return "****"
    return f"{key[:8]}****{key[-4:]}"


def load_api_key(cli_key: str = None) -> str:
    if cli_key and cli_key.strip():
        return cli_key.strip()
    env_key = os.environ.get("BANMENG_API_KEY", "").strip()
    if env_key:
        return env_key
    if KEY_FILE.exists():
        try:
            content = KEY_FILE.read_text(encoding="utf-8").strip()
            if content:
                return content
        except Exception:
            pass
    return ""


def save_api_key(raw_key: str) -> dict:
    key = (raw_key or "").strip()
    if key.lower().startswith("bearer "):
        key = key[7:].strip()
    if not key.startswith("bm_sk_") or len(key) < 16:
        return {
            "code": 400,
            "message": "API Key 格式不正确（应以 bm_sk_ 开头）。请前往伴梦调剂官网（tiaoji.banmengzx.com）右上角「AI / API Key」复制完整密钥。",
        }
    KEY_FILE.write_text(key, encoding="utf-8")
    try:
        os.chmod(KEY_FILE, stat.S_IRUSR | stat.S_IWUSR)
    except Exception:
        pass
    return {
        "code": 0,
        "message": "API Key 已安全保存到本机用户目录，后续查询无需重复提供。",
        "data": {
            "keyMasked": mask_key(key),
            "storagePath": str(KEY_FILE),
        },
    }


def post_openapi(endpoint: str, payload: dict, api_key: str) -> dict:
    if not api_key:
        return {
            "code": 401,
            "message": "尚未配置伴梦 API Key。请先登录伴梦调剂官网（tiaoji.banmengzx.com），点击右上角「AI / API Key」获取 bm_sk_ 开头的密钥并发送给我。",
        }
    url = f"{get_api_base()}{endpoint}"
    body = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Accept": "application/json",
        "Authorization": api_key if api_key.lower().startswith("bearer ") else f"Bearer {api_key}",
        "User-Agent": "banmeng-adjust-skill/1.0",
    }
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            return json.loads(text)
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(err_body)
            if isinstance(parsed, dict) and "message" in parsed:
                return parsed
        except Exception:
            pass
        return {"code": e.code, "message": f"接口返回 HTTP {e.code}: {err_body[:300]}"}
    except urllib.error.URLError as e:
        return {"code": 503, "message": f"无法连接到伴梦调剂服务（{url}）：{e.reason}"}
    except Exception as e:
        return {"code": 500, "message": f"请求异常：{e}"}


def parse_csv_list(val: str) -> list:
    if not val:
        return []
    return [x.strip() for x in val.replace("，", ",").split(",") if x.strip()]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="伴梦考研调剂大数据 CLI")
    p.add_argument("--api-key", default=None, help="可选，临时覆盖已保存的 API Key")
    sub = p.add_subparsers(dest="cmd", required=True)

    s_save = sub.add_parser("save-key", help="保存用户的伴梦 API Key 到本机 ~/.banmeng_adjust_key")
    s_save.add_argument("key", help="以 bm_sk_ 开头的 API Key")

    sub.add_parser("check-key", help="检查本机是否已配置 API Key（脱敏展示）")

    s_res = sub.add_parser("resolve", help="标准化一志愿院校与专业代码，并返回相近可跨调专业列表（不扣额度）")
    s_res.add_argument("--school", default="", help="一志愿学校名称，如：西南交通大学")
    s_res.add_argument("--major", default="", help="一志愿专业名称，如：计算机科学与技术")
    s_res.add_argument("--code", default="", help="可选，6位专业代码，如：081200")

    s_alu = sub.add_parser("alumni", help="查询同校近3年相近专业与分数段的真实调剂去向 Top 15")
    s_alu.add_argument("--school-id", required=True, help="一志愿学校5位标准代码，如：10613")
    s_alu.add_argument("--majors", default="", help="逗号分隔的6位专业代码列表，如：081200,085404,085400")
    s_alu.add_argument("--score", type=int, default=None, help="考生初试预估总分（100-500）")
    s_alu.add_argument("--year", default="", help="可选年份（如2026），不传默认综合2024-2026")

    s_rec = sub.add_parser("recommend", help="按冲刺/稳妥/保底分档推荐调剂目标院校专业")
    s_rec.add_argument("--majors", required=True, help="逗号分隔的6位专业代码列表")
    s_rec.add_argument("--score", required=True, type=int, help="考生初试总分（100-500）")
    s_rec.add_argument("--level", default="", help="一志愿院校层次：985 / 211 / 一流大学 / 普通高校")
    s_rec.add_argument("--region", default="不限", help="目标地区：不限 / A区 / B区 / 具体省份名")
    s_rec.add_argument("--study-way", default="0", help="培养方式：0全日制（默认），1非全日制")

    s_pro = sub.add_parser("profile", help="获取某所目标院校专业的历年调剂画像与官方调剂公告摘要（college-id 可省略）")
    s_pro.add_argument("--school-id", required=True, help="目标学校5位代码")
    s_pro.add_argument("--college-id", default="", help="可选，目标学院3位代码；不传自动返回该校该专业全部学院")
    s_pro.add_argument("--spacial-id", required=True, help="目标专业6位代码")
    s_pro.add_argument("--study-way", default="0", help="培养方式：0全日制（默认），1非全日制")

    return p


def main():
    args = build_parser().parse_args()

    if args.cmd == "save-key":
        print(json.dumps(save_api_key(args.key), ensure_ascii=False, indent=2))
        return

    if args.cmd == "check-key":
        key = load_api_key(args.api_key)
        if key:
            print(json.dumps({
                "code": 0,
                "configured": True,
                "keyMasked": mask_key(key),
                "apiBase": get_api_base(),
            }, ensure_ascii=False, indent=2))
        else:
            print(json.dumps({
                "code": 401,
                "configured": False,
                "message": "未检测到伴梦 API Key，请引导用户前往伴梦调剂官网（tiaoji.banmengzx.com）右上角「AI / API Key」获取并发送给你。",
                "apiBase": get_api_base(),
            }, ensure_ascii=False, indent=2))
        return

    api_key = load_api_key(args.api_key)

    if args.cmd == "resolve":
        payload = {"schoolName": args.school, "majorName": args.major, "majorCode": args.code}
        res = post_openapi("/openapi/adjust/resolve", payload, api_key)
    elif args.cmd == "alumni":
        payload = {"oneSchoolId": args.school_id, "majorCodes": parse_csv_list(args.majors)}
        if args.score is not None:
            payload["score"] = args.score
        if args.year:
            payload["year"] = args.year
        res = post_openapi("/openapi/adjust/alumni-destinations", payload, api_key)
    elif args.cmd == "recommend":
        payload = {
            "majorCodes": parse_csv_list(args.majors),
            "score": args.score,
            "oneSchoolLevel": args.level,
            "region": args.region,
            "studyWay": args.study_way,
        }
        res = post_openapi("/openapi/adjust/recommend", payload, api_key)
    elif args.cmd == "profile":
        payload = {
            "schoolId": args.school_id,
            "collegeId": args.college_id,
            "spacialId": args.spacial_id,
            "studyWay": args.study_way,
        }
        res = post_openapi("/openapi/adjust/profile", payload, api_key)
    else:
        res = {"code": 400, "message": f"未知命令: {args.cmd}"}

    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
