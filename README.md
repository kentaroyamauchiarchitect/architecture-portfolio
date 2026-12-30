# 建築設計事務所サイト

設計実績と事務所概要を掲載する、GitHub Pages 用のウェブサイトです。

## 最初の公開

1. GitHub でリポジトリを作成し、このフォルダーの**中身**を既定ブランチに登録します。`.github/workflows/pages.yml` も含めます。
2. リポジトリの **Settings → Pages → Build and deployment → Source** で **GitHub Actions** を選びます。
3. **Actions → Build and publish GitHub Pages → Run workflow** から既定ブランチを指定して実行します。成功すると **Settings → Pages** に公開URLが表示されます。以降、既定ブランチへのコミットで自動更新されます。

GitHub Free で Pages を利用する場合は公開リポジトリが必要です。公開リポジトリではソースと履歴も閲覧できます。掲載許可を得た情報だけを登録してください。プランと設定の詳細は [GitHub Pages の公式手順](https://docs.github.com/ja/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) をご覧ください。

## 実績の更新

- **追加**　GitHub の `content/projects` を開き、**Add file → Create new file** を選択します。ファイル名は `2027-house.toml` のように付け、下の例を貼り付けて内容を置き換えます。末尾の **Commit changes** から保存します。
- **編集**　対象のファイルを開いて鉛筆アイコンを選びます。変更をコミットすると公開サイトに反映されます。プルリクエストを使う場合は、既定ブランチへマージした時点で反映されます。
- **取り下げ**　対象ファイルを削除してコミットします。

```toml
year = 2027
title = "中庭のある住宅"
location = "東京都"
category = "新築"
description = "木造2階建ての住宅。基本設計・実施設計・工事監理を担当。"
```

年の新しい順に表示されます。英語文を掲載する場合は `title_en`、`location_en`、`category_en`、`description_en` を追加します。省略した欄は英語表示でも日本語になります。複数行の説明は三重引用符 `"""` で囲めます。形式に誤りがある場合は **Actions** のビルドログに対象ファイルと項目が表示されます。

案件名に外部ページへのリンクを付けるには、実績ファイルに `url = "https://example.com/project"` を追加します。説明文を掲載しない場合は、`description` と `description_en` を省略できます。

## 事務所情報を更新する

`content/office.toml` の氏名・事務所名・所在地・事業内容を更新し、`demo = false` にします。モックアップの案内が消え、`sample = true` の実績がサイトの生成対象から外れます。新規の実績に `sample` の指定は不要です。

メールを掲載する場合は、`content/office.toml` の `email_display` に置き換え済みの表記を入力します。区切りのアットマークは `※`、ドメイン内のドットは `◇` で表します。例えば `name ※ example ◇ com` と入力します。

## 手元で確認する

Python 3.11 以上で `python3 build.py` を実行し、`dist/index.html` をブラウザーで開きます。
