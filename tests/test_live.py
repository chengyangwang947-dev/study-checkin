from playwright.sync_api import sync_playwright
import json, time, os

URL = os.environ.get("STUDY_URL", "https://wangchengyang08.rangzijigenghao.online/study/")
SHOT = os.environ.get("SHOT_DIR", "/tmp")
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path="/usr/local/bin/chromium", headless=True, args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": 1280, "height": 960}, locale="zh-CN")
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    page.on("console", lambda m: errors.append("console-error: " + m.text) if m.type == "error" else None)
    page.goto(URL)
    page.wait_for_timeout(800)

    print("TITLE:", page.title())
    print("INITIAL TASKS:", page.locator(".task-item").count())
    print("HERO RATIO:", page.locator("#heroRatio").inner_text(), "PCT:", page.locator("#heroPct").inner_text())
    print("STATS:", page.locator("#statStreak").inner_text(), page.locator("#statDays").inner_text(), page.locator("#statDone").inner_text())
    page.screenshot(path=SHOT + "/study_desktop_1.png", full_page=True)

    # 1) 空提交
    page.click("#addBtn")
    page.wait_for_timeout(200)
    print("EMPTY SUBMIT HINT:", page.locator("#formHint").inner_text(), "| invalid class:", page.locator("#titleInput").get_attribute("class"))
    print("TASK COUNT AFTER EMPTY:", page.locator(".task-item").count())

    # 2) 添加任务
    page.fill("#titleInput", "复习软件测试第 4 章")
    page.select_option("#subjectSelect", "考试复习")
    page.click("#addBtn")
    page.wait_for_timeout(300)
    print("AFTER ADD COUNT:", page.locator(".task-item").count(), "| HINT:", repr(page.locator("#formHint").inner_text()))
    print("TOAST:", page.locator("#toast").inner_text())
    print("LIST SUB:", page.locator("#listSub").inner_text())

    # 2b) 重复任务
    page.fill("#titleInput", "复习软件测试第 4 章")
    page.click("#addBtn")
    page.wait_for_timeout(200)
    print("DUP HINT:", page.locator("#formHint").inner_text(), "| count:", page.locator(".task-item").count())
    page.fill("#titleInput", "")

    # 3) 打卡第一项
    first = page.locator(".task-item").first
    first.locator(".check-btn").click()
    page.wait_for_timeout(500)
    print("AFTER CHECK hero:", page.locator("#heroRatio").inner_text(), page.locator("#heroPct").inner_text(), "| done count:", page.locator(".task-item.done").count())
    print("STATS after check:", page.locator("#statStreak").inner_text(), page.locator("#statDays").inner_text(), page.locator("#statDone").inner_text())
    print("TOAST:", page.locator("#toast").inner_text())
    page.screenshot(path=SHOT + "/study_desktop_2.png", full_page=True)

    # 4) 刷新后数据仍在
    page.reload()
    page.wait_for_timeout(600)
    print("AFTER RELOAD COUNT:", page.locator(".task-item").count(), "| done:", page.locator(".task-item.done").count())
    print("RELOAD hero:", page.locator("#heroRatio").inner_text(), page.locator("#heroPct").inner_text())

    # 5) 下一天 + 空状态 + 添加
    page.click("#nextDay")
    page.wait_for_timeout(300)
    print("NEXT DAY TITLE:", page.locator("#listTitle").inner_text(), "|", page.locator("#listSub").inner_text(), "| empty hidden:", page.locator("#emptyState").get_attribute("hidden"))
    page.fill("#titleInput", "预习明天的课程")
    page.select_option("#subjectSelect", "作业")
    # 注意：添加时若日期输入项是明天
    print("DATE INPUT:", page.locator("#dateInput").input_value())
    page.click("#addBtn")
    page.wait_for_timeout(300)
    print("TOMORROW TASKS:", page.locator(".task-item").count(), "|", page.locator("#listSub").inner_text())

    # 6) 回到今天
    page.click("#backToday")
    page.wait_for_timeout(300)
    print("BACK TODAY:", page.locator("#listSub").inner_text())

    # 7) 周条点击
    cells = page.locator(".day-cell")
    print("WEEK CELLS:", cells.count(), "| selected:", page.locator(".day-cell.selected").inner_text().replace("\n", " "))

    # 8) 删除流程
    n_before = page.locator(".task-item").count()
    page.locator(".task-item").last.locator(".delete-btn").click()
    page.wait_for_timeout(300)
    print("MODAL OPEN:", page.locator("#overlay").get_attribute("class"), "| desc:", page.locator("#modalDesc").inner_text())
    page.click("#modalCancel")
    page.wait_for_timeout(200)
    print("AFTER CANCEL count:", page.locator(".task-item").count(), "== before", n_before)
    page.locator(".task-item").last.locator(".delete-btn").click()
    page.wait_for_timeout(200)
    page.click("#modalConfirm")
    page.wait_for_timeout(300)
    print("AFTER DELETE count:", page.locator(".task-item").count(), "before:", n_before)

    # 9) 清空全部
    page.click("#clearAllBtn")
    page.wait_for_timeout(200)
    print("CLEAR MODAL:", page.locator("#modalDesc").inner_text())
    page.click("#modalConfirm")
    page.wait_for_timeout(300)
    print("AFTER CLEAR tasks:", page.locator(".task-item").count(), "| empty visible:", page.locator("#emptyState").is_visible())
    page.screenshot(path=SHOT + "/study_desktop_empty.png", full_page=True)

    # 10) 载入示例
    page.click("#loadSampleBtn")
    page.wait_for_timeout(300)
    print("AFTER SAMPLE:", page.locator(".task-item").count())

    # 11) 移动端截图
    page.set_viewport_size({"width": 390, "height": 844})
    page.wait_for_timeout(400)
    page.screenshot(path=SHOT + "/study_mobile.png", full_page=True)

    print("ERRORS:", errors)
    browser.close()
