"""Build the public site with Python 3.11+ and no external dependencies."""

from html import escape
from pathlib import Path
from shutil import copyfile
from string import Template
from urllib.parse import urlsplit
import tomllib

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
OUTPUT = ROOT / "dist"


def read_content(path, required, optional=(), flags=(), extra=()):
    try:
        with path.open("rb") as file:
            data = tomllib.load(file)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path.name}: {error}") from error

    translations = {f"{field}_en" for field in (*required, *optional)}
    permitted = set(required) | set(optional) | translations | set(flags) | set(extra)
    unknown = data.keys() - permitted
    if unknown:
        raise ValueError(f"{path.name}: 不明な項目 {', '.join(sorted(unknown))}")
    for field in required:
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"{path.name}: {field} に文字を入力してください")
    for field in (translations | set(optional)) & data.keys():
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
        '<span class="localized">'
        f'<span class="translation" lang="ja">{japanese}</span>'
        f'<span class="translation" lang="en">{escape(english)}</span>'
        '</span>'
    )


def translate(data, field):
    return bilingual(data[field], data.get(f"{field}_en", "").strip())


def project_row(data):
    title = translate(data, "title")
    if "url" in data:
        title = f'<a href="{escape(data["url"], quote=True)}">{title}</a>'
    description = ""
    if data.get("description", "").strip():
        description = f'<p class="project-description">{translate(data, "description")}</p>'
    return (
        '<article class="project">'
        f'<p class="project-year">{data["year"]}</p>'
        '<div class="project-text">'
        f'<h3>{title}</h3>'
        f'<p class="project-meta"><span>{translate(data, "location")}</span>'
        f'<span>{translate(data, "category")}</span></p>'
        f"{description}"
        '</div></article>'
    )


def office_rows(office):
    fields = (
        ("office_name", "名称", "Name"),
        ("name", "代表", "Principal"),
        ("address", "所在地", "Location"),
        ("services", "事業内容", "Services"),
    )
    rows = [
        f'<div class="info info-{field}"><dt>{bilingual(ja, en)}</dt>'
        f'<dd>{translate(office, field)}</dd></div>'
        for field, ja, en in fields
    ]
    email = office.get("email_display", "").strip()
    if email:
        if "@" in email or email.count("※") != 1 or "◇" not in email:
            raise ValueError("office.toml: email_display では @ を ※ に、ドメイン内のドットを ◇ に置き換えてください")
        hint = bilingual(
            "空白を外し、※を半角の @、◇を半角の . に置き換えてください。",
            "Remove the spaces and replace ※ with @ and ◇ with a period.",
        )
        rows.append(
            '<div class="info info-email">'
            f'<dt>{bilingual("メール", "Email")}</dt>'
            f'<dd>{escape(email)}<br><small>{hint}</small></dd></div>'
        )
    return "\n".join(rows)


def build():
    office = read_content(
        CONTENT / "office.toml",
        ("office_name", "name", "address", "services"),
        optional=("intro", "email_display"),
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
            path, ("title", "location", "category"),
            optional=("description",),
            flags=("sample",),
            extra=("year", "url"),
        )
        year = project.get("year")
        if type(year) is not int or not 1000 <= year <= 9999:
            raise ValueError(f"{path.name}: year は西暦4桁の数字を入力してください")
        if "url" in project:
            value = project["url"]
            try:
                url = urlsplit(value) if isinstance(value, str) else None
                if not url or url.scheme != "https" or not url.hostname or url.username:
                    raise ValueError
            except ValueError:
                raise ValueError(f"{path.name}: url に https:// から始まる公開ページのURLを入力してください") from None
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
    office_name_en = office.get("office_name_en", "").strip()
    intro = office.get("intro", "").strip()
    page = template.substitute(
        title=escape(office["office_name"]),
        description=escape(" ".join((intro or office["services"]).split())),
        robots='<meta name="robots" content="noindex">' if demo else "",
        demo_notice=f'<p class="demo">{notice}</p>' if demo else "",
        office_name=bilingual(office["office_name"], office_name_en or office["office_name"]),
        alternate_office_name=(
            bilingual(office_name_en, office["office_name"]) if office_name_en else ""
        ),
        intro_block=f'<p class="intro">{translate(office, "intro")}</p>' if intro else "",
        works_heading=bilingual("設計実績", "Works"),
        office_heading=bilingual("事務所概要", "Office"),
        works=works,
        office=office_rows(office),
    )
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    for filename in ("style.css", "language.js", "favicon.png"):
        copyfile(SITE / filename, OUTPUT / filename)
    print(f"dist/index.html を生成しました（実績 {len(projects)} 件）")


if __name__ == "__main__":
    try:
        build()
    except ValueError as error:
        raise SystemExit(str(error)) from error
