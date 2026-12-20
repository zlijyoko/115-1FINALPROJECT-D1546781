# 衣櫃濕度守護者

學號：D1546781　姓名：曾俐珽

## 1. 解決的情境（使用者故事）

身為住在家裡的學生，我希望衣櫃濕度達到 75% 時，衣櫃旁的蜂鳴器立刻警報，我在房間外或出門時，手機 Dashboard 也看得到，因為我放在衣櫃裡的外套、制服和換季衣物會發霉、有異味，而我平常不會天天打開衣櫃檢查。

現況是「想到才打開衣櫃用手摸、聞味道，再放除濕盒憑感覺更換」，缺點是看不到數字、不知道何時該通風或換除濕劑，換季衣物久放更容易等到發現時已經有霉味。衣櫃是房間的固定家具，不能隨意改裝，所以採用放進去就能用的小型感測節點。

## 2. 硬體清單與接線表

硬體清單：開發版（ESP32）、溫溼度感測器（DHT11）、蜂鳴器、麵包板、杜邦線＊８（公對公）

接線表：
１、DHT11 的 VCC（＋）接 ESP32 的 3V3，電壓 3.3V
２、DHT11 的 DATA（S 或 OUT）接 ESP32 的 GPIO4，電壓 3.3V
３、DHT11 的 GND（－）接 ESP32 的 GND，電壓 0V
４、蜂鳴器的 ＋ 接 ESP32 的 GPIO25，電壓 3.3V
５、蜂鳴器的 － 接 ESP32 的 GND，電壓 0V



## 3. 系統架構圖、爆炸圖與接線圖

[網路架構圖]ESP32 →（Wi-Fi）→ 熱點 →（TCP/1883）→ MQTT Broker（Mosquitto）→ Node-RED → 瀏覽器/手機

[系統架構圖](115-1FINALPROJECT-D1546781/docs/系統架構圖.jpg)

[裝置爆炸圖](115-1FINALPROJECT-D1546781/docs/裝置設備爆炸圖.jpeg)

[麵包板接線圖](115-1FINALPROJECT-D1546781/docs/麵包板接線圖.png)

## 4. MQTT Topic 規劃表

Broker：`mqtt.clearsky.idv.tw:1883`（需帳密）　根 Topic：`D1546781/esp32/`

| Topic | 方向 | Payload 範例 | QoS | Retain |
|---|---|---|---|---|
| `data/dht11` | ESP32 → Broker | `{"sid":"D1546781","temp":26,"hum":72}` | 1 | 否 |
| `cmd` | Dashboard → ESP32 | `buzzer_on` / `buzzer_off` | 1 | 否 |
| `config` | Dashboard／PC → ESP32 | `75` | 1 | 是 |
| `status` | ESP32／Broker → Dashboard | `online` / `offline`（LWT） | 1 | 是 |

QoS、Retain 的選擇理由與斷線處理見 [docs/topics.md](docs/topics.md)。

## 5. 專案結構

```
src/        電腦端 Python：main.py（CLI/MQTT）、sensor.py（解析/判斷/遞迴重試）、storage.py（csv/json/統計）
esp32/      板子端 MicroPython：main.py、wifi_config.example.py
node-red/   flow.json（Node-RED 匯出）
tests/      pytest 自動化測試
docs/       架構圖、爆炸圖、接線圖、Topic 表、接線表、測試案例表
```

## 6. 安裝與執行步驟

### 6.1 電腦端（需 Python 3.10+、uv）

```bash
cd src
uv sync                    # 依 pyproject.toml / uv.lock 建立虛擬環境
uv run main.py             # 啟動 CLI
uv run --group dev pytest ../tests   # 執行自動化測試
```

沒有硬體時，在選單選 `4`（模擬資料）即可跑完整流程。環境變數（選填）：`STUDENT_ID`、`MQTT_HOST`、`MQTT_PORT`。

### 6.2 Broker

本專題使用課程提供的 Broker `mqtt.clearsky.idv.tw:1883`（需帳密），不需自己架設。帳密只放在 `esp32/wifi_config.py`、環境變數與 Node-RED 節點設定，**不上傳 GitHub**。電腦端執行前先設定：

```bash
export MQTT_USER=你的帳號 MQTT_PASSWORD=你的密碼      # Windows PowerShell： $env:MQTT_USER="你的帳號"
```

### 6.3 ESP32

1. 燒錄 MicroPython 韌體，確認有 `umqtt.simple`（沒有的話用 `mip.install("umqtt.simple")`）。
2. 複製 `esp32/wifi_config.example.py` 為 `wifi_config.py`，填入 Wi-Fi 名稱、密碼與 Broker 帳密。
3. 把 `esp32/main.py` 與 `wifi_config.py` 上傳到板子，重新啟動。

### 6.4 Node-RED Dashboard

1. 安裝 Node-RED，並在 Manage palette 安裝 `node-red-dashboard`。
2. 選單 → Import → 選 `node-red/flow.json`，按 Deploy。
3. 雙擊 MQTT 節點 → 編輯 Broker → Security 分頁填入 Broker 帳密，Deploy 後確認節點顯示 connected。
4. 開啟 `http://localhost:1880/ui`。

## 7. 已知問題與未來工作

- DHT11 規格：濕度範圍 20–90% RH、精度約 ±5% RH，溫度為整數、精度約 ±2°C；若要更準可換 DHT22（程式只需把 `dht.DHT11` 改成 `dht.DHT22`）。
- Broker 使用 1883 埠（未加密傳輸）；未來改用 8883 + TLS。
- 蜂鳴器警報會阻塞約 1 秒（連響三聲期間不處理指令）。
- 未來可加入繼電器控制除濕機或風扇、LINE 通知、多衣櫃節點（用 `+` 萬用字元監看）。

## 8. 參考資料與 AI 使用聲明

- 課程講義 W01–W12；MicroPython、paho-mqtt、Node-RED Dashboard、MQTT Broker 官方文件。
- AI 使用聲明：（請依實際情況修改）我自己寫了 ESP32 讀取 DHT11、蜂鳴器與 MQTT 發布的基本程式；使用 Claude 協助補上訂閱與指令處理、LWT、遞迴重連、電腦端 Python（`src/`）、Node-RED flow 與文件模板。
  我自己做了：______（例如：實際接線與實機測試、調整腳位與門檻、修正遇到的錯誤、填寫測試案例）。
  我如何驗證：______（例如：執行 pytest、實機測試 T1–T7、逐行閱讀並能解釋每個函式）。

