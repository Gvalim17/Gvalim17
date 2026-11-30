"""Atualiza a seção "Recently active" do README do perfil com os repositórios públicos mais recentes.

Roda dentro de uma GitHub Action (ver .github/workflows/update-readme.yml).
Usa só a biblioteca padrão do Python.
"""
import json
import os
import re
import urllib.request

USER = "Gvalim17"
README = "README.md"
LIMIT = 5
IGNORE = {USER}  # o próprio repositório do perfil


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=30&type=owner"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def build_lines(repos):
    lines = []
    for repo in repos:
        if repo["name"] in IGNORE or repo.get("fork") or repo.get("archived") or repo.get("private"):
            continue
        date = repo["pushed_at"][:10]
        desc = (repo.get("description") or "").strip()
        line = f"- [{repo['name']}]({repo['html_url']}) · {date}"
        if desc:
            line += f" · {desc}"
        lines.append(line)
        if len(lines) == LIMIT:
            break
    return lines or ["- Nothing public this week. Most of my work is in private repositories."]


def main():
    with open(README, encoding="utf-8") as f:
        content = f.read()
    block = "\n".join(build_lines(fetch_repos()))
    new = re.sub(
        r"(<!-- recent:start -->).*?(<!-- recent:end -->)",
        lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}",
        content,
        flags=re.S,
    )
    if new != content:
        with open(README, "w", encoding="utf-8") as f:
            f.write(new)


if __name__ == "__main__":
    main()
