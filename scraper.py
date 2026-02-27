mkdir ~/swiss_scraper
cat > ~/swiss_scraper/scraper.py << 'ENDOFFILE'
import time
import csv
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

COMPANIES = [
    "Bär Dachtechnik AG",
    "NEBA Gruppe",
    "NEBA Platten AG",
    "NEBA Maler AG",
    "NEBA Therm AG",
    "NEBA Renocasa AG",
    "Siegrist und Tschuor AG",
    "NEGRI Immobilien AG"
]

CAREER_PATHS = {
    "Bär Dachtechnik AG": "//*[@id='hNavigation']/ul/li[3]/a",
    "NEBA Gruppe": "//*[@id='hNavigation']/ul/li[4]/a",
    "NEBA Platten AG": "//*[@id='hNavigation']/ul/li[3]/a",
    "NEBA Maler AG": "//*[@id='hNavigation']/ul/li[2]/a",
    "NEBA Therm AG": "//*[@id='hNavigation']/ul/li[1]/a",
    "NEBA Renocasa AG": "//*[@id='hNavigation']/ul/li[3]/a",
    "Siegrist und Tschuor AG": "//*[@id='hNavigation']/ul/li[3]/a",
    "NEGRI Immobilien AG": "//*[@id='hNavigation']/ul/li[3]/a"
}

JOB_BUTTON_XPATH = "/html/body/div[2]/div[1]/main/section/div[2]/div/div/div/article/div/div/div/div[2]/div/a"

def safe_text(locator):
    try:
        if locator.count() > 0:
            return locator.first.text_content().strip()
    except:
        pass
    return ""

def scrape_accordions(page, company_name):
    print(f"Scraping accordions for {company_name}...")
    seen_jobs = set()
    accordions = page.locator("xpath=//*[starts-with(@id,'accordion_')]")

    for i in range(accordions.count()):
        acc = accordions.nth(i)
        acc.scroll_into_view_if_needed()
        time.sleep(0.5)

        try:
            acc.locator("xpath=./div[1]").click()
        except:
            acc.locator("xpath=./div[1]/h2").click()
        time.sleep(0.5)

        articles = acc.locator("xpath=./div[2]/div/div/article")
        for j in range(articles.count()):
            base = articles.nth(j)

            job_title = safe_text(base.locator("xpath=.//div/div/div/div[1]/p[3]/strong/span"))
            if not job_title:
                acc_header_text = safe_text(acc.locator("xpath=./div[1]/h2"))
                if acc_header_text.lower() == "dachdecker flachdach":
                    job_title = acc_header_text

            if not job_title or job_title in seen_jobs:
                continue
            seen_jobs.add(job_title)

            print(f"   Found job: {job_title}")

            h1 = safe_text(base.locator("xpath=.//div/div/div/div[3]/p[1]/strong"))
            h1_data = safe_text(base.locator("xpath=.//div/div/div/div[3]/p[2]"))
            h2 = safe_text(base.locator("xpath=.//div/div/div/div[3]/p[3]/strong"))
            h2_data = safe_text(base.locator("xpath=.//div/div/div/div[3]/p[4]"))
            h3 = safe_text(base.locator("xpath=.//div/div/div/div[3]/p[5]/strong"))
            h3_data = safe_text(base.locator("xpath=.//div/div/div/div[3]/p[6]"))

            pdf_el = base.locator("xpath=.//div/div/div/div[3]/p[7]/a")
            pdf_name = safe_text(pdf_el)
            pdf_url = urljoin(page.url, pdf_el.first.get_attribute("href")) if pdf_el.count() else ""

            second_article = acc.locator("xpath=./div[2]/div/div/article[2]")
            if second_article.count() > 0:
                second_heading = safe_text(second_article.locator("xpath=.//div/div/div/div[1]/h3"))
                second_heading_data = safe_text(second_article.locator("xpath=.//div/div/div/div[1]/p"))
                nested_name = safe_text(second_article.locator("xpath=.//div/div/div/div[2]/div/div/div[2]/div/p/strong"))
                nested_desc = safe_text(second_article.locator("xpath=.//div/div/div/div[2]/div/div/div[2]/div/p"))
                phones_emails = second_article.locator("xpath=.//div/div/div/div[2]/div/div/div[2]/div/p/a")
                phone1 = safe_text(phones_emails.nth(0)) if phones_emails.count() > 0 else ""
                phone2 = safe_text(phones_emails.nth(1)) if phones_emails.count() > 1 else ""
                email = safe_text(phones_emails.nth(2)) if phones_emails.count() > 2 else ""
            else:
                second_heading = second_heading_data = nested_name = nested_desc = phone1 = phone2 = email = ""

            if job_title.lower() in ["vorarbeiter flachdach", "dachdecker flachdach"]:
                second_heading_data = ""
                nested_name = "Bär Dachtechnik AG"
                nested_desc = "Bär Dachtechnik AG\nMichael Bär\nUntere Brühlstrasse 21\n4800 Zofingen"
                phone1 = "062 746 22 88"
                phone2 = ""
                email = "michael.baer@baerdachtechnik.ch"

            yield [
                company_name, job_title,
                h1, h1_data,
                h2, h2_data,
                h3, h3_data,
                pdf_name, pdf_url,
                second_heading, second_heading_data,
                nested_name, nested_desc,
                phone1, phone2, email
            ]

def run_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=300)
        page = browser.new_page()
        page.set_default_timeout(45000)

        with open("job_data.csv", "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow([
                "Company", "Job Title",
                "Heading1", "Heading1 Data",
                "Heading2", "Heading2 Data",
                "Heading3", "Heading3 Data",
                "PDF Name", "PDF URL",
                "Second Heading", "Second Heading Data",
                "Nested Name", "Nested Desc",
                "Phone1", "Phone2", "Email"
            ])

            page.goto("https://www.baerdachtechnik.ch", wait_until="domcontentloaded")
            print("Opened main page")
            time.sleep(2)

            for company_name in COMPANIES:
                print(f"Selecting company: {company_name}")
                page.click("xpath=/html/body/header/div/div[1]/div/div[1]")
                time.sleep(1)
                page.click(f"xpath=//div[contains(@class,'domain_selector_option') and normalize-space()='{company_name}']")
                page.wait_for_load_state("networkidle")
                print(f"Selected {company_name}")

                page.click("xpath=//*[@id='hHamburger']")
                page.click(CAREER_PATHS[company_name])
                page.wait_for_load_state("networkidle")
                print("Opened Career page")

                if company_name == "NEBA Gruppe":
                    print("Using accordion flow for NEBA Gruppe")
                    for row in scrape_accordions(page, company_name):
                        writer.writerow(row)
                else:
                    print("Using popup flow for company")
                    job_btn = page.locator(f"xpath={JOB_BUTTON_XPATH}")
                    with page.expect_popup() as pop:
                        job_btn.first.click()

                    job_page = pop.value
                    job_page.wait_for_load_state("networkidle")
                    print("Popup tab opened, scraping jobs...")

                    for row in scrape_accordions(job_page, company_name):
                        writer.writerow(row)

                    job_page.close()
                    print("Closed popup tab")

                page.goto("https://www.baerdachtechnik.ch", wait_until="domcontentloaded")
                print("Back to main page for next company")
                time.sleep(2)

        browser.close()
        print("DONE")

if __name__ == "__main__":
    run_flow()