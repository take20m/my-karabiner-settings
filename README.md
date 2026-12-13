# my-karabiner-settings

個人用の Karabiner-Elements 設定（`karabiner.json`）です。

MacBook 内蔵キーボード（US 配列）専用です。基本配列（Layer 0）のルールには `device_if` 条件（`vendor_id` 1452 / `product_id` 834）を設定しており、内蔵キーボードだけに効きます。外付けキーボードには効きません。

## 配列

### Layer 0（基本配列）

![](images/layer0.svg)

- キー全体を左上に 1 段ずらしたような配置で、数字の段に QWERTY の上段、Q の段に A の段、A の段に Z の段の文字が来ます（例: 物理キー `` ` `` → `Q`、`tab` → `A`、`caps` → `Z`）。
- 物理 `I`: 単押しで `H`、長押しで右 `shift`
- 物理 `M`: 単押しで `space`、長押しで `control`
- 物理 `V`: `command`、物理 `,`: `shift`、物理 `]`: `delete`（⌫）、物理 `R`: `tab`、物理 `O`: 左クリック
- 物理 `X` を押している間は Layer 3、物理 `C` を押している間は Layer 1 になります。
- いくつかのキーは無効化しています（画像で灰色）。

### Layer 1（物理 C を押している間）

![](images/layer1.svg)

- 矢印キー（物理 `2` / `Q` / `W` / `E` が ↑ / ← / ↓ / →）
- `esc`（物理 `tab`）
- 左右クリック
- `⌘[` / `⌘]`
- `⇧⌘4` / `⇧⌘5`（スクリーンショット）
- 英数 / かな（物理 `M` / `,`）など

### Layer 3（物理 X を押している間）

![](images/layer3.svg)

- 数字（物理 `tab`〜`R` が `1`〜`5`、`I`〜`]` が `6`〜`0`）
- 記号（`` ! / \ ; ' - = ` , . [ ] ``）

### 画像の見方

- 各キーの左上の小さい文字が物理キー、中央の大きい文字が入力される文字です。
- 灰色のキーは無効、点線のキーは Layer 0 と同じ動作です。

## 導入手順

前提: macOS と Karabiner-Elements がインストールされていること。

1. このリポジトリをクローンするか、ZIP でダウンロードして解凍します。
2. Karabiner-Elements をインストールします。

![](images/img1.png)

3. Karabiner-Elements を開き、「Misc」の「Export & Import」から `karabiner.json` を読み込みます。

![](images/img2.png)

設定が反映されていれば OK です。

![](images/img3.png)

## 設定を更新するとき

配列画像（`images/layer0.svg`、`images/layer1.svg`、`images/layer3.svg`）は `scripts/render_layout.py` が `karabiner.json` から生成します。Python 3 の標準ライブラリのみで動作します。`karabiner.json` を更新したら、`python3 scripts/render_layout.py` を実行して画像を作り直します。

ローカル設定をリポジトリに反映する手順は次のとおりです。

```sh
cp ~/.config/karabiner/karabiner.json .
python3 scripts/render_layout.py
```
