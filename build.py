"""Build the public site with Python 3.11+ and no external dependencies."""

from html import escape
from pathlib import Path
from shutil import copyfile
from string import Template
import tomllib

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
OUTPUT = ROOT / "dist"


def read_content(path, required, flags=(), extra=()):
    try:
        with path.open("rb") as file:
            data = tomllib.load(file)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path.name}: {error}") from error

    translations = {f"{field}_en" for field in required}
    unknown = data.keys() - set(required) - translations - set(flags) - set(extra)
    if unknown:
        raise ValueError(f"{path.name}: 不明な項目 {', '.join(sorted(unknown))}")
    for field in required:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"{path.name}: {field} に文字を入力してください")
    for field in translations & data.keys():
        if not isinstance(data[field], str):
            raise ValueError(f"{path.name}: {field} に文字を入力してください")
    for field in flags:
        if field in data and type(data[field]) is not bool:
            raise ValueError(f"{path.name}: {field} は true または false を入力してください")
    return data


def bilingual(japanese, english):
    japanese = escape(japanese)
    if not english:
        return f'<span lang="ja">{japanese}</span>'
    return (
        f'<span class="translation" lang="ja">{japanese}</span>'
        f'<span class="translation" lang="en">{escape(english)}</span>'
    )


def translate(data, field):
    return bilingual(data[field], data.get(f"{field}_en", "").strip())


def project_row(data):
    return (
        '<details><summary>'
        f'<span>{data["year"]}</span>'
        f'<b>{translate(data, "title")}</b>'
        f'<span>{translate(data, "location")}</span>'
        f'<span>{translate(data, "category")}</span>'
        '</summary>'
        f'<p>{translate(data, "description")}</p></details>'
    )


def office_rows(office):
    fields = (
        ("office_name", "名称", "Name"),
        ("name", "代表", "Principal"),
        ("address", "所在地", "Location"),
        ("services", "業務内容", "Services"),
    )
    return "\n".join(
        f'<div class="info"><span>{bilingual(ja, en)}</span>'
        f'<div>{translate(office, field)}</div></div>'
        for field, ja, en in fields
    )


def build():
    office = read_content(
        CONTENT / "office.toml",
        ("office_name", "name", "intro", "address", "services"),
        flags=("demo",),
    )
    if "demo" not in office:
        raise ValueError("office.toml: demo に true または false を入力してください")
    demo = office["demo"]
    if not demo and (
        office["office_name"] == "森川直人建築設計事務所"
        or office["name"] == "森川 直人"
        or "〇" in office["address"]
    ):
        raise ValueError("office.toml: 事務所名・氏名・所在地を確認してから demo を false にしてください")

    projects = []
    for path in sorted((CONTENT / "projects").glob("*.toml")):
        project = read_content(
            path, ("title", "location", "category", "description"),
            flags=("sample",),
            extra=("year",),
        )
        year = project.get("year")
        if type(year) is not int or not 1000 <= year <= 9999:
            raise ValueError(f"{path.name}: year は西暦4桁の数字を入力してください")
        if demo or not project.get("sample", False):
            projects.append(project)

    projects.sort(key=lambda item: item["year"], reverse=True)
    works = "\n".join(project_row(project) for project in projects)
    if not works:
        works = f'<p>{bilingual("掲載中の実績はありません。", "No projects listed.")}</p>'

    notice = bilingual(
        "モックアップ｜氏名・所在地・実績は掲載例です。",
        "Mockup | Office and project information is illustrative.",
    ) if demo else ""
    template = Template((SITE / "index.template.html").read_text(encoding="utf-8"))
    page = template.substitute(
        title=escape(office["office_name"]),
        description=escape(" ".join(office["intro"].split())),
        robots='<meta name="robots" content="noindex">' if demo else "",
        demo_notice=f'<p class="demo">{notice}</p>' if demo else "",
        office_name=bilingual(office["office_name"], office.get("office_name_en") or office["office_name"]),
        role=bilingual("建築家", "Architect"),
        name=translate(office, "name"),
        alternate_name=bilingual(
            office.get("name_en", ""), office["name"],
        ) if office.get("name_en") else "",
        intro=translate(office, "intro"),
        works_heading=bilingual("設計実績", "Works"),
        works_subheading=bilingual("Works", "設計実績"),
        office_heading=bilingual("事務所概要", "Office"),
        office_subheading=bilingual("Office", "事務所概要"),
        top_label=bilingual("ページ上部へ", "Back to top"),
        works=works,
        office=office_rows(office),
    )
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    for filename in ("style.css", "language.js", "drawing.js"):
        copyfile(SITE / filename, OUTPUT / filename)
    print(f"dist/index.html を生成しました（実績 {len(projects)} 件）")


if __name__ == "__main__":
    try:
        build()
    except ValueError as error:
        raise SystemExit(str(error)) from error
