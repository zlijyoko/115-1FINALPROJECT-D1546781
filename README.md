# 115-1FINALPROJECT-D1546781

學號：D1546781　姓名：曾俐珽
用 ESP32 + DHT11 監測衣櫃濕度，超過門檻時本地亮燈響鈴，並透過 MQTT 與 Node-RED Dashboard 通知、遠端控制與記錄。

1. 解決的情境（使用者故事）

身為住在家裡的學生，我希望衣櫃濕度超過 70% 時，衣櫃旁的燈與蜂鳴器立刻警示，我在房間外或出門時，手機 Dashboard 也看得到，並且能遠端關閉蜂鳴器、調整門檻，因為我放在衣櫃裡的外套、制服和換季衣物會發霉、有異味，而我平常不會天天打開衣櫃檢查。

現況是「想到才打開衣櫃用手摸、聞味道，再放除濕盒憑感覺更換」，缺點是看不到數字、不知道何時該通風或換除濕劑，換季衣物久放更容易等到發現時已經有霉味。我住在家裡，衣櫃是房間的固定家具，不能隨意搬動或改裝，所以採用不需改造衣櫃、放進去即可使用的小型感測節點。

2. 硬體清單與接線表


3. 系統架構圖與裝置爆炸圖


4. MQTT Topic 規劃表


5. 專案結構

```
src/        電腦端 Python：main.py（CLI/MQTT）、sensor.py（解析/判斷/遞迴重試）、storage.py（csv/json/統計）
esp32/      板子端 MicroPython：main.py、wifi_config.example.py
node-red/   flow.json（Node-RED 匯出）
tests/      pytest 自動化測試
docs/       架構圖、爆炸圖、Topic 表、接線表、測試案例表
```

6. 安裝與執行步驟

### 6.1 電腦端（需 Python 3.10+、uv）

```bash
cd src
uv sync                    # 依 pyproject.toml / uv.lock 建立虛擬環境
uv run main.py             # 啟動 CLI（Windows 與 macOS/Linux 相同）
uv run --group dev pytest ../tests   # 執行自動化測試
```

沒有硬體時，在選單選 `4`（模擬資料）即可跑完整流程。環境變數（選填）：`STUDENT_ID`、`MQTT_HOST`、`MQTT_PORT`。

### 6.2 Mosquitto Broker

安裝 Mosquitto 並啟動（預設 1883）。若 ESP32 需連到電腦，Mosquitto 要允許區網連線，
在 `mosquitto.conf` 加入：

```
listener 1883
allow_anonymous true
```

（僅限自己的區網測試；正式環境請設定帳密。）

### 6.3 ESP32

1. 燒錄 MicroPython 韌體，確認有 `umqtt.simple`（沒有的話用 `mip.install("umqtt.simple")`）。
2. 複製 `esp32/wifi_config.example.py` 為 `wifi_config.py`，填入 Wi-Fi、Broker IP、學號。
3. 把 `esp32/main.py` 與 `wifi_config.py` 上傳到板子，重新啟動。

### 6.4 Node-RED Dashboard

-1. 安裝 Node-RED，並在 Manage palette 安裝 `node-red-dashboard`。
-2. 選單 → Import → 選 `node-red/flow.json`。
-3. 確認 `mqtt-broker` 設定節點的 Broker 位址，按 Deploy。
-4. 開啟 `http://localhost:1880/ui`。


7. 已知問題與未來工作

- DHT11 取樣間隔至少約 1 秒，本專案每 10 秒上報一次。
- DHT11 規格：濕度量測範圍 20–90% RH、精度約 ±5% RH，溫度為整數、精度約 ±2°C，所以判斷門檻時要預留誤差；若要更準可換 DHT22（程式只需把 `dht.DHT11` 改成 `dht.DHT22`）。
- 目前只有蜂鳴器與 LED 當致動器；未來可接繼電器控制除濕機或小風扇。
- Broker 目前允許匿名連線，只適合自己的區網；未來加入帳密與 TLS。
- 未來可做多衣櫃（用 `+` 萬用字元同時監看多個節點）與 LINE 通知。


8. 參考資料與 AI 使用聲明

- 課程講義 W01–W12；MicroPython、paho-mqtt、Node-RED Dashboard 官方文件。
- AI 使用聲明：（請依實際情況修改）使用 Claude 協助產生專案架構與程式草稿（`src/`、`esp32/`、`node-red/flow.json`、文件模板）。
  我自己做了：______（例如：實際接線與實機測試、調整腳位、修改門檻、修正遇到的錯誤、填寫測試案例）。
  我如何驗證：______（例如：執行 pytest、實機測試 T1–T6、逐行閱讀並能解釋每個函式）。
