import sys
from typing import List
from loguru import logger
import time
import json
import random
import os
import re
import shutil
from Config.settings import PROJECT_FOLDER_NAME, TEMP_FILES, USER_FILES, USER_SESSIONS, PY_REFRESH_THREAD, MACHINE_ID, \
    JKF_GOOGLE_SITE_KEY, SET_CRACK_VENDOR, CRACK_SERVICE
from Modules.check_url_bs4 import Check_URL_Bs4
from unicaps import CaptchaSolver, CaptchaSolvingService, exceptions
import logging
import asyncio
from playwright.async_api import Playwright, async_playwright, expect, ElementHandle, \
    TimeoutError as PlaywrightTimeoutError
import pickle
import string
import hashlib
from unicaps import CaptchaSolver, CaptchaSolvingService, exceptions
from datetime import datetime

class Login:
    def __init__(self, POST_URL=None, POST_ACC=None, POST_PWD=None):
        # 建立資料匣
        self.THREAD_ID = self.parse_url(POST_URL)
        logger.info(f'網址=>{POST_URL} , THREAD ID => {self.THREAD_ID}')
        self.free_on_directory = f'{TEMP_FILES}/{self.THREAD_ID}/'
        self.directory = f'{USER_FILES}/'
        self.POST_URL = POST_URL
        self.POST_ACC = POST_ACC
        self.POST_PWD = POST_PWD
        # 確保目錄存在
        if not os.path.exists(self.free_on_directory):
            os.makedirs(self.free_on_directory, 0o777)
        if not os.path.exists(self.directory):
            os.makedirs(self.directory, 0o777)
        logger.info(f'TEMP_FILES => {TEMP_FILES}')

    async def run(self, retries=3) -> List[int | str | ElementHandle | None]:
        for attempt in range(retries):
            try:
                local_time = time.localtime()
                start = time.time()
                STATUS_CODE = '0'
                POST_PUBLISHED = ''
                # 使用 async with 確保 Playwright 資源被正確釋放
                async with async_playwright() as playwright:
                    browser = await playwright.chromium.launch(headless=False)
                    context = await browser.new_context()
                    page = await context.new_page()
                    await context.tracing.start(screenshots=True, snapshots=True)
                    page.set_default_timeout(180000)

                    # 檢查 URL 是否存在
                    try:
                        Check_URL = Check_URL_Bs4()
                        Check_URL_Exist = Check_URL.run(self.THREAD_ID)
                        if not Check_URL_Exist:
                            return [0, 0, 0, '', '305', POST_PUBLISHED]
                    except Exception as e:
                        logger.debug(f'判斷URL失敗{e}')
                        logger.warning(f'Check_URL: %s' % e)
                        return [0, 0, 0, '', '305', POST_PUBLISHED]

                    # 訪問登入頁面
                    try:
                        response = await page.goto("https://www.jkforum.net/member.php?mod=logging&action=login")
                        if response:
                            status = response.status
                            print(f"開始進行刷新 => HTTP Status Code: {status}, time: {time.strftime('%Y/%m/%d %H:%M:%S', time.localtime())}")
                            if status != 200:
                                return [0, 0, 0, '', '305', POST_PUBLISHED]
                        else:
                            print("主機沒有回應。")
                            return [0, 0, 0, '', '305', POST_PUBLISHED]
                    except Exception as e:
                        await self._take_screenshot(page, "response_error")
                        logger.warning(f'response: %s' % e)
                        return [0, 0, 0, '', '305', POST_PUBLISHED]

                    # 點擊密碼登入按鈕
                    try:
                        await page.frame_locator("#pan-oauth-card iframe").get_by_role("button", name="密碼登入").click(timeout=60000)
                    except Exception as e:
                        await self._take_screenshot(page, "pan-oauth-card_iframe_error")
                        logger.warning(f'pan-oauth-card iframe: %s' % e)
                        return [0, 0, 0, '', '303', POST_PUBLISHED]

                    # 填寫帳號
                    try:
                        await page.frame_locator("#pan-oauth-card iframe").get_by_placeholder("輸入你的JKF帳號或是E-mail").click(timeout=60000)
                        await page.wait_for_timeout(1000)
                        await page.frame_locator("#pan-oauth-card iframe").get_by_placeholder("輸入你的JKF帳號或是E-mail").fill(self.POST_ACC)
                    except Exception as e:
                        await self._take_screenshot(page, "POST_ACC_error")
                        logger.warning(f'POST_ACC: %s' % e)
                        return [0, 0, 0, '', '303', POST_PUBLISHED]

                    # 點擊密碼輸入框
                    try:
                        await page.wait_for_timeout(1000)
                        await page.frame_locator("#pan-oauth-card iframe").get_by_role("textbox", name="輸入你的JKF密碼").click(timeout=60000)
                    except Exception as e:
                        await self._take_screenshot(page, "pan-oauth-card_iframe_pwd_error")
                        logger.warning(f'#pan-oauth-card iframe: %s' % e)
                        return [0, 0, 0, '', '303', POST_PUBLISHED]

                    # 填寫密碼
                    try:
                        await page.wait_for_timeout(1000)
                        await page.frame_locator("#pan-oauth-card iframe").get_by_role("textbox", name="輸入你的JKF密碼").fill(self.POST_PWD)
                    except Exception as e:
                        await self._take_screenshot(page, "POST_PWD_error")
                        logger.warning(f'POST_PWD: %s' % e)
                        return [0, 0, 0, '', '303', POST_PUBLISHED]

                    # 點擊登入按鈕
                    try:
                        await page.frame_locator("#pan-oauth-card iframe").get_by_role("button", name="登入").click(timeout=60000)
                    except Exception as e:
                        await self._take_screenshot(page, "login_click_error")
                        logger.warning(f'登入: %s' % e)
                        return [0, 0, 0, '', '303', POST_PUBLISHED]

                    await page.wait_for_timeout(2000)

                    # 處理 reCAPTCHA
                    try:
                        # 等待頁面載入完成
                        await page.wait_for_timeout(3000)
                        
                        # 多種方式檢測 reCAPTCHA
                        is_exist = False
                        iframe_locator = page.frame_locator("#pan-oauth-card iframe")
                        
                        # 方法1：檢查 .pan-recaptcha
                        try:
                            recaptcha_elem = iframe_locator.locator(".pan-recaptcha")
                            is_exist = await recaptcha_elem.count() > 0
                            if is_exist:
                                print("方法1：找到 .pan-recaptcha 元素")
                        except:
                            pass
                        
                        # 方法2：檢查 reCAPTCHA iframe
                        if not is_exist:
                            try:
                                recaptcha_iframe = iframe_locator.locator("iframe[src*='recaptcha']")
                                is_exist = await recaptcha_iframe.count() > 0
                                if is_exist:
                                    print("方法2：找到 reCAPTCHA iframe")
                            except:
                                pass
                        
                        # 方法3：檢查 g-recaptcha div
                        if not is_exist:
                            try:
                                g_recaptcha = iframe_locator.locator("div[class*='g-recaptcha']")
                                is_exist = await g_recaptcha.count() > 0
                                if is_exist:
                                    print("方法3：找到 g-recaptcha div")
                            except:
                                pass
                        
                        # 方法4：檢查是否存在 g-recaptcha-response
                        if not is_exist:
                            try:
                                response_elem = iframe_locator.locator("#g-recaptcha-response")
                                is_exist = await response_elem.count() > 0
                                if is_exist:
                                    print("方法4：找到 g-recaptcha-response")
                            except:
                                pass
                        
                        print(f"google reCAPTCHA 是否有顯示 : {'是' if is_exist else '否'}")

                        if is_exist:
                            print(f"開始破解google reCAPTCHA - 使用改進方法")
                            logger.info("準備呼叫 _solve_recaptcha_improved 方法")
                            try:
                                success = await self._solve_recaptcha_improved(page)
                                logger.info(f"_solve_recaptcha_improved 執行完成，結果: {success}")
                                if not success:
                                    logger.error("改進的 reCAPTCHA 處理失敗")
                                    return [0, 0, 0, '', '302', '']
                            except Exception as solve_exc:
                                logger.error(f"_solve_recaptcha_improved 執行異常: {solve_exc}")
                                await self._take_screenshot(page, "solve_recaptcha_exception")
                                return [0, 0, 0, '', '302', '']
                        else:
                            logger.info("reCAPTCHA 未檢測到，跳過破解步驟")
                    except Exception as exc:
                        print(f"檢測 reCAPTCHA 時發生錯誤: {exc}")
                        print(f"繼續登入中，可能尚未出現 google reCAPTCHA。")

                    # 點擊我的帳戶
                    try:
                        await page.wait_for_timeout(1000)
                        await page.locator("#mn_myaccount > .mniconbox").click(timeout=60000)
                        await page.wait_for_timeout(1000)
                    except Exception as e:
                        await self._take_screenshot(page, "mniconbox_error")
                        logger.warning(f'mniconbox: %s' % e)
                        return [0, 0, 0, '', '303', '']

                    # 訪問帖子頁面
                    try:
                        await page.goto(f"https://www.jkforum.net/thread-{self.THREAD_ID}-1-1.html")
                        await page.wait_for_timeout(1000)
                    except PlaywrightTimeoutError as exc:
                        await self._take_screenshot(page, "page_load_error")
                        logger.warning(f'登入頁面讀取失敗: %s' % exc)
                        return [0, 0, 0, '', '303', '']

                    # 檢查登入是否成功
                    username = await page.inner_text('.avatar_info > a:first-child')
                    if not username:
                        print(f"登入失敗: 無法找到用戶名 (.avatar_info > a:first-child)")
                        return [0, 0, 0, '', '303', '']

                    print(f"登入成功:{username}")
                    now_time = datetime.now()
                    logger.info(f"登入成功:{username}-{now_time}")

                    # 提取發表時間
                    try:
                        published_element = await page.query_selector('.subline > span:nth-child(2)')
                        await page.wait_for_timeout(1000)
                        POST_PUBLISHED = await published_element.inner_text()
                        print(f'發表時間：{POST_PUBLISHED}')
                        logger.info(f'發表時間：{POST_PUBLISHED}')
                    except Exception as e:
                        await self._take_screenshot(page, "published_time_error")
                        trc_time_ymd = time.strftime('%Y_%m_%d_%H_%M', local_time)
                        await context.tracing.stop(path=f"traces/file_{trc_time_ymd}.zip")
                        logger.warning(f'subline > span:nth-child(2): %s' % e)
                        return [0, 0, 0, '', '305', '']

                    # 提取 og:image
                    og_image = None
                    try:
                        og_image_meta = await page.query_selector('meta[property="og:image"]')
                        if og_image_meta:
                            og_image = await og_image_meta.get_attribute('content')
                        print(f"og:image: {og_image}")
                    except Exception as e:
                        logger.warning(f'og:image extraction failed: %s' % e)

                    # 檢查置頂狀態
                    try:
                        topthread_status = await page.query_selector('.topthread_status')
                        if topthread_status:
                            topthread_status_text = await topthread_status.inner_text()
                            if topthread_status_text:
                                remain_min = re.sub("營業狀態：現在有空，剩下|分鐘", "", topthread_status_text).replace(" ", "")
                                remain_min = re.sub(r'\s+', '', remain_min)
                                print(f'目前還剩下{remain_min}分鐘')

                                k_setstatus_image_src = ""
                                k_setstatus = await topthread_status.query_selector('#k_setstatus')
                                img_element = await k_setstatus.query_selector('img')
                                k_setstatus_image_src = await img_element.evaluate('(element) => element.src')

                                print(k_setstatus_image_src)
                                if 'freenow_on' in k_setstatus_image_src:
                                    print(f'顯示現在有空')
                                    check_free = 1
                                elif 'freenow_off' in k_setstatus_image_src:
                                    print(f'顯示現在沒空')
                                    check_free = 0
                                else:
                                    print(f'尚未購買至頂廣告,請洽詢JKF')
                                    check_free = 2

                                topthread_tips = await page.query_selector('.topthread_tips')
                                topthread_tips_text = await topthread_tips.inner_text()
                                match = re.search(r'(\d{4}-\d{1,2}-\d{1,2} \d{2}:\d{2})', topthread_tips_text)
                                topthread_remain_date = match.group(1) if match else ""

                                logger.info(f'置頂截止時間到為: {topthread_remain_date}')

                                # 處理 18 歲確認對話框
                                fwin_dialog_submit = await page.query_selector('#fwin_dialog_submit')
                                if fwin_dialog_submit:
                                    await fwin_dialog_submit.click()
                                    await page.wait_for_timeout(1000)


                                logger.info(f'fwin_dialog_submit: {fwin_dialog_submit}')
                                if check_free == 1:
                                    await k_setstatus.click()
                                    await page.wait_for_timeout(1000)
                                    fwin_dialog_close = await page.query_selector('#fwin_dialog_close')
                                    if fwin_dialog_close:
                                        await fwin_dialog_close.click()
                                        await page.wait_for_timeout(1000)
                                
                                logger.info(f'check_free: {check_free}')        

                                # 點擊刷新按鈕
                                k_setstatus_free_on = await page.query_selector('#k_setstatus')
                                await k_setstatus_free_on.click()
                                await page.wait_for_timeout(1000)

                                logger.info(f'k_setstatus_free_on: {k_setstatus_free_on}')       
                                # 處理驗證碼
                                user_files = f"{USER_FILES}/{self.THREAD_ID}/"
                                temp_files = TEMP_FILES
                                proxy_on_myth = 0
                                temp_file_name = ''.join(random.choice(string.ascii_letters + string.digits) for x in range(10))
                                if not os.path.exists(user_files):
                                    os.makedirs(user_files)


                                logger.info("user_files")
                                captcha_element = await page.wait_for_selector('#captcha', state='visible')
                                captcha_screenshot = await captcha_element.screenshot()
                                code_img = f"{temp_files}/{temp_file_name}.png"
                                with open(code_img, 'wb') as file:
                                    file.write(captcha_screenshot)


                                logger.info(f'code_img: {code_img}')      
                                CA_POS = None
                                ca_pos_tried = set()
                                while True:
                                    while CA_POS is None or CA_POS in ca_pos_tried:
                                        CA_POS = random.randint(0, len(SET_CRACK_VENDOR) - 1)
                                    logger.info(f'ALL={len(SET_CRACK_VENDOR)}, SET_CRACK_VENDOR -> {CA_POS}')
                                    CA_KEY = SET_CRACK_VENDOR[CA_POS]
                                    GET_CaptchaSolver_SERVICE = CRACK_SERVICE[CA_POS]
                                    solver = CaptchaSolver(GET_CaptchaSolver_SERVICE, api_key=CA_KEY)
                                    balance = solver.get_balance()
                                    logger.info(f'USE CA => {CA_POS}, 使用前餘額 {balance}')
                                    if balance <= 0.01:
                                        ca_pos_tried.add(CA_POS)
                                        if len(ca_pos_tried) == len(SET_CRACK_VENDOR):
                                            logger.error("所有破解服務都無餘額")
                                            break
                                        continue
                                    break
                                    
                                captcha_input = ""
                                start_time = time.time()
                                logger.info(f'start_time: {start_time}')     
                                try:
                                    with open(code_img, "rb") as open_img:
                                        while True:
                                            solved = solver.solve_image_captcha(open_img, is_phrase=False, is_case_sensitive=True)
                                            await page.wait_for_timeout(1000)

                                            if solved.solution.text:
                                                captcha_input = solved.solution.text
                                                balance = solver.get_balance()
                                                logger.info(f'圖片文字數字解析: {solved.solution.text}, 使用後餘額: {balance}')
                                                if captcha_input and time.time() - start_time > 1:
                                                    await page.wait_for_timeout(1000)
                                                    captcha_input_element = await page.wait_for_selector('#captcha_input', state='visible')
                                                    await captcha_input_element.fill(captcha_input)
                                                break

                                            if time.time() - start_time > 60:
                                                logger.info("超時未能解析圖形碼")
                                                break
                                except exceptions.UnicapsException as exc:
                                    logger.warning(f'solved.solution: %s' % exc)
                                    logger.debug(f'reCAPTCHA v2 solving exception: %s' % exc)
                                finally:
                                    if os.path.exists(code_img):
                                        os.remove(code_img)

                                captcha_input_element = await page.wait_for_selector('#captcha_input', state='visible')
                                await captcha_input_element.fill(captcha_input)
                                await page.wait_for_timeout(500)
                                await page.click('button.pn')
                                print(f'刷新成功')
                                logger.info(f"{self.POST_ACC}:刷新成功")
                                STATUS_CODE = '301'

                                await page.wait_for_timeout(2000)
                                await page.goto(f"https://www.jkforum.net/thread-{self.THREAD_ID}-1-1.html")

                                print(f"判斷刷新結果{self.THREAD_ID}")
                                logger.info(f"判斷刷新結果{self.THREAD_ID}")
                                topthread_status = await page.query_selector('.topthread_status')
                                if topthread_status:
                                    topthread_status_text = await topthread_status.inner_text()
                                    if topthread_status_text:
                                        remain_min = re.sub("營業狀態：現在有空，剩下|分鐘", "", topthread_status_text).replace(" ", "")
                                        remain_min = re.sub(r'\s+', '', remain_min)
                                        print(f'刷新後剩下{remain_min}分鐘')
                            else:
                                print("找到的 topthread_status 元素沒有內部文字。")
                                logger.info("找到的 topthread_status 元素沒有內部文字。")
                                return [0, 0, 0, '', '304', POST_PUBLISHED]
                        else:
                            print("未找到目前有空的元素,判定尚未購買廣告!")
                            logger.info(f'未找到目前有空的元素,判定尚未購買廣告!')
                            return [0, 0, 0, '', '304', POST_PUBLISHED]
                    except Exception as e:
                        await self._take_screenshot(page, "topthread_status_error")
                        logger.info(f'判斷無回傳剩餘時間失敗{e}')
                        return [0, 0, 0, og_image, '309', POST_PUBLISHED]

                    end = time.time()
                    print(f"執行時間: {end - start} 秒")
                    logger.info(f'end-{end - start}')
                    print([check_free, remain_min, topthread_remain_date, og_image, STATUS_CODE, POST_PUBLISHED])
                    logger.info([check_free, remain_min, topthread_remain_date, og_image, STATUS_CODE, POST_PUBLISHED])
                    return [check_free, remain_min, topthread_remain_date, og_image, STATUS_CODE, POST_PUBLISHED]

            except Exception as e:
                if hasattr(e, 'errno') and e.errno == -32:  # EPIPE error
                    print(f'：EPIPE。重試第 {attempt + 1} 次...')
                    await asyncio.sleep(30)
                else:
                    print(f'其他錯誤: {e}')
                    logger.info(f'其他錯誤{e}')
                    return [0, 0, 0, '', '309', POST_PUBLISHED]
            finally:
                # 清理臨時檔案目錄
                if os.path.exists(self.free_on_directory):
                    shutil.rmtree(self.free_on_directory, ignore_errors=True)

    async def _solve_recaptcha_improved(self, page):
        """基於早期成功方式的 reCAPTCHA 處理方法"""
        print("=== _solve_recaptcha_improved 方法開始執行 ===")
        logger.info("=== _solve_recaptcha_improved 方法開始執行 ===")
        try:
            # 準備 reCAPTCHA 元素 - 使用成功的簡單方式
            print("開始破解google reCAPTCHA")
            await page.frame_locator("#pan-oauth-card iframe").locator(".pan-recaptcha").evaluate(
                'var element = document.getElementById("g-recaptcha-response"); element.style.display = "";')
            await page.wait_for_timeout(2000)
            
            # 破解前先檢查所有第三方服務餘額
            print("=== 檢查所有第三方驗證碼服務餘額 ===")
            logger.info("=== 檢查所有第三方驗證碼服務餘額 ===")
            
            available_services = []
            for i, (api_key, service_type) in enumerate(zip(SET_CRACK_VENDOR, CRACK_SERVICE)):
                try:
                    temp_solver = CaptchaSolver(service_type, api_key=api_key)
                    balance = temp_solver.get_balance()
                    print(f'服務 {i} ({service_type}): 餘額 {balance}')
                    logger.info(f'服務 {i} ({service_type}): 餘額 {balance}')
                    
                    if balance > 0.01:
                        available_services.append((i, api_key, service_type, balance))
                        print(f'✓ 服務 {i} 可用，餘額充足')
                        logger.info(f'✓ 服務 {i} 可用，餘額充足')
                    else:
                        print(f'✗ 服務 {i} 餘額不足')
                        logger.warning(f'✗ 服務 {i} 餘額不足')
                        
                except Exception as e:
                    print(f'✗ 服務 {i} 檢查失敗: {e}')
                    logger.error(f'✗ 服務 {i} 檢查失敗: {e}')
            
            if not available_services:
                print("所有破解服務都無餘額或無法連接")
                logger.error("所有破解服務都無餘額或無法連接")
                return False
                
            print(f"找到 {len(available_services)} 個可用服務")
            logger.info(f"找到 {len(available_services)} 個可用服務")
            
            # 選擇餘額最多的服務
            best_service = max(available_services, key=lambda x: x[3])
            CA_POS, CA_KEY, GET_CaptchaSolver_SERVICE, best_balance = best_service
            
            print(f"選擇服務 {CA_POS} ({GET_CaptchaSolver_SERVICE})，餘額: {best_balance}")
            logger.info(f'最終選擇: 服務 {CA_POS}, 餘額 {best_balance}')
            
            solver = CaptchaSolver(GET_CaptchaSolver_SERVICE, api_key=CA_KEY)
            
            # 解決 reCAPTCHA - 使用早期成功的同步方式
            try:
                print("開始呼叫 reCAPTCHA 解決服務")
                logger.info("開始呼叫 reCAPTCHA 解決服務")
                solved = solver.solve_recaptcha_v2(
                    site_key=JKF_GOOGLE_SITE_KEY,
                    page_url='https://www.jkforum.net/member.php?mod=logging&action=login'
                )
                await page.wait_for_timeout(8000)
                print(f"reCAPTCHA 解決完成，token: {solved.solution.token[:20]}...")
                logger.info(f"reCAPTCHA 解決完成，token: {solved.solution.token[:20]}...")
            except Exception as exc:
                await page.screenshot(
                    path=f"errors_shot/trb_recaptcha_1_{time.strftime('%Y_%m_%d_%H_%M_%s', time.localtime())}.png")
                logger.debug(f'reCAPTCHA v2 solving exception: {exc}')
                print(f"reCAPTCHA 解決失敗: {exc}")
                return False
            
            # 注入 token - 使用早期成功的方式
            try:
                print("開始注入 reCAPTCHA token")
                logger.info("開始注入 reCAPTCHA token")
                await page.frame_locator("#pan-oauth-card iframe").locator(".pan-recaptcha").evaluate(
                    f'document.getElementById("g-recaptcha-response").innerHTML = "{solved.solution.token}";')
                await asyncio.sleep(3)
                
                # 獲取 grecaptcha 客戶端配置 - 使用早期成功的精確方式
                val = await page.frame_locator("#pan-oauth-card iframe").locator(".pan-recaptcha").evaluate('''
                    () => {
                        let list0 = ___grecaptcha_cfg.clients; 
                        return list0;
                    }
                ''')
                print("成功獲取 grecaptcha 客戶端配置")
                logger.info("成功獲取 grecaptcha 客戶端配置")
            except Exception as exc:
                await page.screenshot(
                    path=f"errors_shot/trb_recaptcha_2_{time.strftime('%Y_%m_%d_%H_%M_%s', time.localtime())}.png")
                logger.debug(f'reCAPTCHA v2 token injection exception: {exc}')
                print(f"Token 注入失敗: {exc}")
                return False
            
            # 執行回調 - 使用早期成功的精確路徑方式
            try:
                await asyncio.sleep(1)
                first_layer = val['0']
                second_layer_keys = first_layer.keys()
                third_layer_keys = first_layer[list(second_layer_keys)[0]].keys()
                gids = f'{list(second_layer_keys)[0]}.{list(third_layer_keys)[0]}'
                await asyncio.sleep(1)
                js_code = f"window.___grecaptcha_cfg.clients[0].{gids}.callback('{solved.solution.token}');"
                
                print(f"執行回調，路徑: clients[0].{gids}")
                logger.info(f"執行回調，路徑: clients[0].{gids}")
                
                result = await page.frame_locator("#pan-oauth-card iframe").locator(".pan-recaptcha").evaluate(js_code)
                print("reCAPTCHA 回調執行成功")
                logger.info("reCAPTCHA 回調執行成功")
                return True
                
            except Exception as exc:
                await page.screenshot(
                    path=f"errors_shot/trb_recaptcha_3_{time.strftime('%Y_%m_%d_%H_%M_%s', time.localtime())}.png")
                logger.debug(f'reCAPTCHA v2 callback exception: {exc}')
                print(f"reCAPTCHA 回調執行失敗: {exc}")
                return False
                
        except Exception as e:
            print(f"=== _solve_recaptcha_improved 方法執行異常: {e} ===")
            logger.error(f"改進的 reCAPTCHA 處理失敗: {e}")
            import traceback
            logger.error(f"詳細錯誤信息: {traceback.format_exc()}")
            await self._take_screenshot(page, "recaptcha_improved_error")
            return False
        finally:
            print("=== _solve_recaptcha_improved 方法執行結束 ===")
    

    async def _take_screenshot(self, page, error_type: str):
        """Helper method to take a screenshot on error."""
        screenshot_path = f"errors_shot/trb_{error_type}_{time.strftime('%Y_%m_%d_%H_%M_%s', time.localtime())}.png"
        await page.screenshot(path=screenshot_path)

    def parse_url(self, POST_URL=None):
        try:
            pattern = r'/thread-(\d{6,12})-1-1.html'
            match = re.search(pattern, POST_URL)
            if not match:
                logger.info(f'URL格式錯誤: {POST_URL}')
                return '0'
            thread_id = match.group(1)
            if not thread_id.isdigit() or len(thread_id) > 12 or len(thread_id) < 6:
                logger.info(f'thread_id:{thread_id},資料不正確')
                return '0'
            return thread_id
        except Exception as e:
            logger.debug(f'parse_url-{e}')
            logger.warning(f'parse_url: %s' % e)
            return '9453'

    def extract_date_from_html(self, html_string, include_time=True, date_format='YYYY/mm/dd'):
        plain_text = re.sub('<[^>]+>', '', html_string)
        if include_time:
            if date_format == 'YYYY/mm/dd':
                pattern = r'(\d{4}-\d{1,2}-\d{1,2} \d{2}:\d{2}:\d{2})'
            elif date_format == 'YYYY-mm-dd':
                pattern = r'(\d{4}-\d{1,2}-\d{1,2} \d{2}:\d{2}:\d{2})'
        else:
            if date_format == 'YYYY/mm/dd':
                pattern = r'(\d{4}-\d{1,2}-\d{1,2})'
            elif date_format == 'YYYY-mm-dd':
                pattern = r'(\d{4}-\d{1,2}-\d{1,2})'
        matches = re.findall(pattern, plain_text)
        return matches