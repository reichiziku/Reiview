![Reiview — Frame review for CG and VFX](docs/banner.svg)

<p align="center">
  <a href="#english">English</a>　·　<a href="#japanese">日本語</a>　·　<a href="https://github.com/reichiziku/Reiview/releases/download/v1.1/Reiview-1.1-Windows-x64.zip"><b>Download for Windows x64</b></a>　·　<a href="https://github.com/reichiziku/Reiview/releases/tag/v1.1">v1.1</a>
</p>

<a id="english"></a>
## English

Review a numbered image sequence, switch EXR passes without losing your frame, and pin a note exactly where a change is needed. Reiview runs locally on Windows and stores previews and annotations alongside the project. The portable build includes Python and the imaging libraries.

### First review

1. [Download the Windows ZIP](https://github.com/reichiziku/Reiview/releases/download/v1.1/Reiview-1.1-Windows-x64.zip) and extract it to a writable folder. The green **Code → Download ZIP** button gives you source files only.
2. Drop your project folder onto **Install.cmd**. Reiview creates a portable **`_Reiview`** folder inside it. Do this once per project.
3. Drop a folder containing one numbered sequence, or a single image, onto **`_Reiview\Import.cmd`**. The viewer opens in your browser. Use **`_Reiview\Review.cmd`** to return later.
4. Press **P**, click the image, type a note and press **Ctrl + Enter**. Click the pin to find its card. Choose **This frame only** for a one-frame fix.

For a quick review without a project copy, use **Import.cmd** directly in the extracted folder. Keep the console open while reviewing. Switch between English and Japanese in the header.

### PowerShell installation

Open PowerShell **in the project folder** and run the following commands. The [installer](Install-Reiview.ps1) downloads the v1.1 archive, checks SHA-256 and stops if `_Reiview` already exists. No GitHub account, Git or system Python is required.

```powershell
$setup = Join-Path $env:TEMP 'Install-Reiview.ps1'
Invoke-WebRequest -UseBasicParsing 'https://github.com/reichiziku/Reiview/releases/download/v1.1/Install-Reiview.ps1' -OutFile $setup
& $setup -Project (Get-Location).ProviderPath
```

If your workstation restricts PowerShell scripts, use **Install.cmd** from the extracted ZIP. For an offline installation, place the [ZIP](https://github.com/reichiziku/Reiview/releases/download/v1.1/Reiview-1.1-Windows-x64.zip) and [checksum](https://github.com/reichiziku/Reiview/releases/download/v1.1/Reiview-1.1-Windows-x64.zip.sha256) together and pass `-Archive 'D:\Tools\Reiview-1.1-Windows-x64.zip'` to the installer.

<details>
<summary>Already have the extracted ZIP? Install from a terminal without a PowerShell script</summary>

Run this from the extracted Reiview folder. Replace the example path with your existing project directory.

```powershell
.\runtime\python.exe -B -X utf8 start.py install "D:\Show"
```

</details>

### Review controls

| Action | Shortcut |
| --- | --- |
| Play / pause · step one frame | **Space** · **← / →** |
| Zoom · pan | Mouse wheel · middle-button drag |
| Pin · comment · save | **P** · **C** · **Ctrl + Enter** |
| Brush · rectangle · ellipse | **B** · **R** · **E** |
| Line · arrow · constrain angle or proportions | **L** · **A** · **Shift** |
| Hide / show markup · fullscreen | **M** · **F** |
| Undo / redo unsaved strokes | **Ctrl + Z** · **Ctrl + Shift + Z** |

**Notes** belong to a version, pass and frame. Resolve a note to hide its markup, reopen it from **Resolved**, or restore deleted notes from **Trash**. **Save PNG** writes an annotated frame to the version’s `exports` folder.

**Send to Codex** copies or drags open notes across passes into a chat. Review the text before sending. It can include local paths, filenames and note IDs. Saved drawings reference the local notes file, so use PNG for someone without access to the project. **Mark sent** excludes those saved notes from the next batch. Reiview never submits the chat message itself.

### Formats and storage

- **EXR** — flat, single-part RGB/RGBA with named passes. Includes Alpha, depth, normals and Cryptomatte ID previews when present. No deep EXR, multipart EXR or matte extraction.
- **Color** — EXR with an ACEScg tag uses ACEScg input. The fallback is Linear Rec.709. The display transform is ACES 1.0 SDR Video. JPEG previews are for review. Keep the original EXRs for grading.
- **JPG, PNG, TIFF** — RGB input treated as sRGB. Arnold frame rate is used when available. Default playback is 24 fps.
- **Local playback** — All opened 1.1 installations share one server per Windows user. Library paths are remembered in `%LOCALAPPDATA%\Reiview\Libraries`. Close old 1.0 servers first. The server listens on `127.0.0.1` starting at port 8742. On a shared drive, each person launches their own local viewer. Refresh to see others’ saved notes. The current pass is preloaded in browser memory.

```text
Project/
├── renders/                       Original frames
└── _Reiview/
    ├── Import.cmd · Review.cmd
    ├── Projects/<project>/<shot>/v001/
    │   ├── frames/ · passes/      JPEG previews
    │   ├── clip.json · passes.json
    │   ├── notes.json             Notes, pins and drawings
    │   └── exports/               Annotated PNGs
    └── History/                   Local code changes
```

Each import creates a new version. **Save all** before closing the tab. Drafts are session-only. Keep originals outside `_Reiview`. Removing that folder also removes notes, exports and local customizations. Archive anything you want to keep first.

<a id="japanese"></a>
## 日本語

Reiview は、CG・VFX 制作向けの Windows 用ローカルレビューツールです。連番画像を再生し、同じフレームのまま EXR のパスを切り替えて、修正箇所に直接ピンを打てます。プレビューやコメントはプロジェクト内に保存されます。

### はじめて使うとき

1. [Windows 版 ZIP](https://github.com/reichiziku/Reiview/releases/download/v1.1/Reiview-1.1-Windows-x64.zip) をダウンロードし、書き込み可能な場所に展開します。GitHub の緑色の **Code → Download ZIP** には実行環境が含まれていません。
2. プロジェクトのフォルダーを **Install.cmd** にドラッグ＆ドロップします。フォルダー内に **`_Reiview`** が作成されます。インストールはプロジェクトごとに一度だけです。
3. 連番画像が1種類入ったフォルダー、または静止画1枚を **`_Reiview\Import.cmd`** にドロップします。ブラウザーでビューアーが開きます。次回からは **`_Reiview\Review.cmd`** で開けます。
4. 画面上部で **日本語** を選択します。**P** キーを押して修正箇所をクリックし、コメントを入力して **Ctrl + Enter** で保存します。特定のフレームだけを修正する場合は「このフレームのみ」を選択してください。

一時的に確認するだけなら、展開先の **Import.cmd** に直接ドロップできます。レビュー中はコンソールを開いたままにしてください。

### PowerShell でインストール

**プロジェクトのルートフォルダー** で PowerShell を開き、以下を実行します。[インストーラー](Install-Reiview.ps1) は v1.1 の ZIP を取得し、SHA-256 を照合します。既存の `_Reiview` は上書きしません。GitHub アカウント、Git、Python の事前インストールは不要です。

```powershell
$setup = Join-Path $env:TEMP 'Install-Reiview.ps1'
Invoke-WebRequest -UseBasicParsing 'https://github.com/reichiziku/Reiview/releases/download/v1.1/Install-Reiview.ps1' -OutFile $setup
& $setup -Project (Get-Location).ProviderPath
```

社内の設定でスクリプトの実行が制限されている場合は、ZIP を展開して **Install.cmd** を使用してください。オフライン環境では ZIP と [チェックサム](https://github.com/reichiziku/Reiview/releases/download/v1.1/Reiview-1.1-Windows-x64.zip.sha256) を同じ場所に保存し、インストーラーに `-Archive 'D:\Tools\Reiview-1.1-Windows-x64.zip'` を指定します。

<details>
<summary>展開済みの ZIP からコマンドでインストールする場合</summary>

展開した Reiview フォルダーで、下記のパスを既存のプロジェクトフォルダーに変更して実行します。

```powershell
.\runtime\python.exe -B -X utf8 start.py install "D:\Show"
```

</details>

### 主な操作

| 操作 | ショートカット |
| --- | --- |
| 再生・一時停止 ／ コマ送り | **Space** ／ **←・→** |
| ズーム ／ 画面の移動 | ホイール ／ 中ボタンドラッグ |
| ピン ／ コメント ／ 保存 | **P** ／ **C** ／ **Ctrl + Enter** |
| ブラシ ／ 長方形 ／ 楕円 | **B** ／ **R** ／ **E** |
| 直線 ／ 矢印 ／ 角度・縦横比の固定 | **L** ／ **A** ／ **Shift** |
| 注釈の表示切り替え ／ 全画面表示 | **M** ／ **F** |
| 未保存の描画を元に戻す ／ やり直す | **Ctrl + Z** ／ **Ctrl + Shift + Z** |

**コメント**はバージョン、パス、フレームごとに保存されます。ピンをクリックすると対応するカードが表示されます。解決したコメントは「解決済み」から再開でき、削除したコメントは「ゴミ箱」から復元できます。「PNG を保存」で注釈付き画像を `exports` に書き出せます。

**「Codex に送る」** をクリックすると、全パスの未送信コメントをまとめてコピーできます。カードをチャット欄にドラッグすることもできます。ファイル名やローカルパスが含まれるため、送信前に内容を確認してください。チャットへの送信は手動です。送信後に「送信済みにする」を押すと、次回の対象から外れます。共有フォルダーにアクセスできない相手には注釈付き PNG を使用してください。

### 対応形式とデータ管理

- **EXR** — シングルパートの RGB／RGBA と名前付きパスに対応。アルファ、深度、法線、Cryptomatte の ID を確認できます。Deep EXR、マルチパート EXR、マット抽出には対応していません。
- **色管理** — ACEScg の記載がある EXR は ACEScg、それ以外は Linear Rec.709 として扱います。表示変換は ACES 1.0 SDR Video です。JPEG プレビューは確認用です。カラーグレーディングには元の EXR を使用してください。
- **JPG・PNG・TIFF** — RGB 画像を sRGB として扱います。再生速度には Arnold のフレームレートを使用し、取得できない場合は 24 fps になります。
- **共有ドライブ** — 各自の PC で **Review.cmd** を起動します。他の人のコメントを反映するにはページを再読み込みしてください。選択中のパスはブラウザーのメモリに読み込まれます。

1.1 では同じ Windows ユーザーが開いた各プロジェクトでサーバーを共有します。ライブラリのパスは `%LOCALAPPDATA%\Reiview\Libraries` に保存されます。旧版のサーバーは先に終了してください。

インポートのたびに新しいバージョンが作成されます。下書きはタブを閉じる前に「すべて保存」で保存してください。元のレンダー画像は `_Reiview` の外に置いてください。**`_Reiview` を削除すると、コメント、書き出した PNG、ローカルの変更履歴も消えます。** 必要なデータは先にバックアップしてください。

---

### Developer notes · 開発者向け

Windows x64 / CPython 3.12 with pip · Windows x64 版の CPython 3.12 と pip を使用します。

```powershell
py -3.12 Development/setup_runtime.py
py -3.12 Development/package.py
.\Review.cmd
```

[Changelog](CHANGELOG.md) · [Release files / リリース一覧](https://github.com/reichiziku/Reiview/releases)
