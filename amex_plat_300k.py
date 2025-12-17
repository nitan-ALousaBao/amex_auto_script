import time
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

# === 🔗 链接配置 ===
URL_REFERRAL = "https://www.americanexpress.com/en-us/referral/business/business-platinum-charge-card?CORID=J~I~A~Y~I~Z~Y~N~J~2-1765945181728-1666616&GENCODE=349992403599705&extlink=US-MGM-USEFULLINKS-copypaste-795-201279-KA64%3A9999&ref=JIAYIZYNJ2&v=2&xl=cp19"
URL_PUBLIC   = "https://www.americanexpress.com/us/credit-cards/business/business-credit-cards/american-express-business-platinum-credit-card-amex/"

# ⚙️ 参数设置
CHECKS_PER_IP = 20       # 每次连刷多少个窗口
TARGET_POINTS = 300000   # 目标分数
# =================

def get_browser():
    chrome_options = Options()
    chrome_options.add_argument("--incognito")
    chrome_options.add_experimental_option("detach", True) 
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--log-level=3")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def main():
    print("========================================")
    print(f"   Amex Hunter: Anti-Teaser Mode       ")
    print(f"   目标: {TARGET_POINTS} (拒绝 'AS HIGH AS')")
    print("========================================")

    batch_count = 0
    current_url = URL_REFERRAL
    mode_name = "Referral Link"

    while True:
        batch_count += 1
        print(f"\n[ 第 {batch_count} 轮 IP ] " + "="*30)
        print("请去 Surfshark 切换 IP...")
        print("-" * 40)
        print(f"👉 当前模式: 【 {mode_name} 】")
        print("⌨️  指令: [Enter]开始 | [p]切Public | [r]切Referral | [q]退出")
        print("-" * 40)
        
        user_input = input(">>> 请输入指令: ").strip().lower()
        
        if user_input == 'q':
            break
        elif user_input == 'p':
            current_url = URL_PUBLIC
            mode_name = "Public Link"
            print("🔵 模式已切换为: PUBLIC")
        elif user_input == 'r':
            current_url = URL_REFERRAL
            mode_name = "Referral Link"
            print("🟢 模式已切换为: REFERRAL")

        print(f"\n⚡ 开始 {CHECKS_PER_IP} 次检测...\n")

        for i in range(1, CHECKS_PER_IP + 1):
            print(f"  > [{i}/{CHECKS_PER_IP}] 打开中...", end="", flush=True)
            
            driver = get_browser()
            
            try:
                driver.get(current_url)
                time.sleep(3.5) 
                
                # 获取页面全部文字
                page_text = driver.find_element(By.TAG_NAME, "body").text.upper() # 转大写方便匹配
                
                # === 🛑 核心修改：先检查是不是 'AS HIGH AS' ===
                # 逻辑：如果发现了 "AS HIGH AS 300,000" 这种连在一起的字，直接杀掉
                teaser_match = re.search(r"AS\s+HIGH\s+AS\s+300,000", page_text)
                
                if teaser_match:
                    print(f" 🗑️ 垃圾: 'AS HIGH AS' (画饼) -> 关闭")
                    driver.quit()
                    time.sleep(1)
                    continue # 跳过本次循环剩下的步骤
                
                # === ✅ 正常的数字识别逻辑 ===
                # 寻找 "数字 + MEMBERSHIP REWARDS"
                match = re.search(r"(\d{2,3},?\d{3})\s+MEMBERSHIP REWARDS", page_text)
                
                if match:
                    points_str = match.group(1)
                    points_value = int(points_str.replace(",", ""))
                    
                    if points_value >= TARGET_POINTS:
                        print(f" ✅ 抓到: {points_str} -> 💎 JACKPOT! 真的 300k! 保留窗口!")
                        # 成功！保留窗口
                    else:
                        print(f" ❌ 抓到: {points_str} -> 关闭")
                        driver.quit()
                else:
                    print(" ⚠️ 识别失败 -> 暂时保留")
            
            except Exception as e:
                print(f" ❌ 错误 -> 跳过")
                try:
                    driver.quit()
                except:
                    pass
            
            time.sleep(1)

    print("\n程序结束。")

if __name__ == "__main__":
    main()