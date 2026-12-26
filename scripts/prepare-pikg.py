#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--owner", required=True, help="实验发布者的真实 did:bns:...；不填猜测身份")
parser.add_argument("--image", default="local/buckyos-vaultwarden:0.1.1-amd64")
parser.add_argument("--project-dir", type=Path, default=ROOT, help="独立打包工作目录；已有元数据不覆盖")
parser.add_argument("--domain", required=True, help="目标应用的 HTTPS origin，不含路径或凭据")
args = parser.parse_args()
if not re.fullmatch(r"did:bns:[a-z0-9]+(?:[.-][a-z0-9]+)*", args.owner):
    parser.error("本实验模板只接受小写 did:bns:... 发布者身份")
label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
if not re.fullmatch(rf"https://{label}(?:\.{label})+", args.domain) or len(args.domain) > 261:
    parser.error("--domain 必须是小写 HTTPS DNS origin，不含端口、路径或凭据")
target = args.project_dir.resolve() / "dapp_meta"
if target.exists():
    parser.error("dapp_meta 已存在；请先检查已有文件，脚本不会覆盖")
app = json.loads((ROOT / "packaging" / "app.template.json").read_text())
app["did"] = f"did:bns:vaultwarden-lab.{args.owner.removeprefix('did:bns:')}"
app["owner"] = args.owner
app["author"] = args.owner
app["service_config_tips"]["container_param"] = f"-e DOMAIN={args.domain}"
pikg = json.loads((ROOT / "packaging" / "pikg.template.json").read_text())
pikg["sub_pkgs"]["amd64_docker_image"]["source"]["image"] = args.image
target.mkdir(parents=True)
for name, value in [("app.json", app), ("pikg.json", pikg)]:
    (target / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
print(f"Generated {target}; run buckyos pikg doctor/build/pack/info before installing.")
