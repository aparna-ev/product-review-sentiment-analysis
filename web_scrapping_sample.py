
import nltk
nltk.download('vader_lexicon')
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
url ="https://www.amazon.in/Visio-World-inches-VW32A-Ready/dp/B07MKFNHKG/ref=sr_1_3?crid=T7K3QCMO3Z2Z&dib=eyJ2IjoiMSJ9.Bu8kxZBvtXTXPj6WsMclJv88Q9wBLzNePat_PvQPUskqR-JljjyLYRjhNy4JuN7RxkVsC6O2EQbcFelxIjhQMaKGI6ciNyK8E484c8O9uACSNivhldrdnEU7UkTN6GQE8m08hloOGgRUO0MF0rLaYm-7sAwJvfahvLQpHcBplSE93SbJM_8svmwJpXZCwOvToMBlRzuadBtVvazkARcydjwXVo4SloOQ4kM8tLOHq00.zw9hAk8o72vEekRAFV7AfPsA9B9RTtrne94NOOfHHzM&dib_tag=se&keywords=tv&qid=1764828260&sprefix=tv%2Caps%2C242&sr=8-3&th=1"

from urllib.request import urlretrieve

def amn_single_prdct(url):
    def setup_driver(headless=True):
        chrome_options = Options()
        if headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920x1080")
        chrome_options.add_argument(
            'user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36'
        )
        return webdriver.Chrome(options=chrome_options)

    driver = setup_driver()
    driver.get(url)
    time.sleep(3)

    data = {
        'product_name': None,
        'product_photo': None,
        'product_price': None,
        'product_features': {},
        'product_reviews': []   # ✅ new field for reviews
    }

    # -----------------------------
    # Product Title
    # -----------------------------

    try:
        title = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.ID, "productTitle"))
        ).text.strip()
        data['product_name'] = title
    except Exception:
        data['product_name'] = None

    # -----------------------------
    # Product Image
    # -----------------------------
    try:
        img = driver.find_element(By.ID, "landingImage").get_attribute("src")
        data['product_photo'] = img
    except NoSuchElementException:
        pass

    # -----------------------------
    # Product Price
    # -----------------------------
    try:
        try:
            price = driver.find_element(By.CSS_SELECTOR, "span.a-price").text.strip()
            if not price:
                raise NoSuchElementException
        except NoSuchElementException:
            price = driver.find_element(
                By.CSS_SELECTOR, "span.a-price .a-offscreen"
            ).get_attribute("textContent").strip()
        data['product_price'] = price
        print(price)
    except Exception:
        data['product_price'] = None

    # -----------------------------
    # ✅ SPECIFICATIONS TABLES (Phones, Electronics, etc.)
    # -----------------------------
    all_table_xpaths = [
        "//table[contains(@id,'productDetails_techSpec_section_')]//tr",
        "//table[@id='productDetails_detailBullets_sections1']//tr",
        "//table[contains(@class,'a-normal a-spacing-micro')]//tr"
    ]

    for xpath in all_table_xpaths:
        rows = driver.find_elements(By.XPATH, xpath)
        for r in rows:
            try:
                key = r.find_element(By.XPATH, ".//td[1]//span").text.strip()
                value = r.find_element(By.XPATH, ".//td[2]//span").text.strip()
                if key and value:
                    data['product_features'][key] = value
            except Exception:
                continue

    # -----------------------------
    # ✅ WATCH FEATURES SECTION
    # -----------------------------
    try:
        watch_features = driver.find_elements(
            By.XPATH, "//div[@class='a-section' and @role='list']//div[contains(@class,'product-facts-detail')]"
        )
        for w in watch_features:
            try:
                key = w.find_element(By.XPATH, ".//div[contains(@class,'a-col-left')]//span[@class='a-color-base']").text.strip()
                value = w.find_element(By.XPATH, ".//div[contains(@class,'a-col-right')]//span[@class='a-color-base']").text.strip()
                if key and value:
                    data['product_features'][key] = value
            except Exception:
                continue
    except Exception:
        pass

    # -----------------------------
    # ✅ ABOUT THIS ITEM SECTION (All Products)
    # -----------------------------
    try:
        about_header = driver.find_elements(By.XPATH, "//h3[contains(text(),'About this item')]")
        if about_header:
            about_items = driver.find_elements(
                By.XPATH, "//h3[contains(text(),'About this item')]/following::ul[1]//li//span"
            )
            for idx, li in enumerate(about_items, start=1):
                text = li.text.strip()
                if text:
                    data['product_features'][f"About_Item_{idx}"] = text
    except Exception:
        pass

    # ==========================================================
    # 🆕 NEW BLOCK — “FEATURE BULLETS” SECTION (Backpacks, Bags, etc.)
    # ==========================================================
    try:
        feature_items = driver.find_elements(By.CSS_SELECTOR, "#feature-bullets ul li span.a-list-item")
        for idx, li in enumerate(feature_items, start=1):
            text = li.text.strip()
            if text:
                data['product_features'][f"Feature_Bullet_{idx}"] = text
    except Exception:
        pass
    # ==========================================================

    # ==========================================================
    # 🆕 NEW BLOCK — PRODUCT REVIEWS (only review text)
    # ==========================================================
    try:
        # Go to reviews section if available
        review_elements = driver.find_elements(By.CSS_SELECTOR, "li[data-hook='review']")
        print(review_elements)
        for r in review_elements:
            print(r)
            try:
                review_text = r.find_element(By.CSS_SELECTOR, "span[data-hook='review-body']").text.strip()
                if review_text:
                    data['product_reviews'].append(review_text)
            except Exception:
                continue

        # If no reviews found on the main page, check if a link exists

        if not data['product_reviews']:
            try:
                reviews_link = driver.find_element(By.CSS_SELECTOR, "a[data-hook='see-all-reviews-link-foot']").get_attribute("href")
                driver.get(reviews_link)
                time.sleep(2)
                review_elements = driver.find_elements(By.CSS_SELECTOR, "div[data-hook='review']")
                for r in review_elements:
                    try:
                        review_text = r.find_element(By.CSS_SELECTOR, "span[data-hook='review-body']").text.strip()
                        if review_text:
                            data['product_reviews'].append(review_text)
                    except Exception:
                        continue
            except Exception:
                pass
    except Exception:
        pass
    # ==========================================================




    total_compound_score = 0
    total_pos_score = 0
    total_neu_score = 0
    total_neg_score = 0


    sid_obj = SentimentIntensityAnalyzer()

    for sentence in data['product_reviews']:
        print("++++++++++++++___________________")
        sentiment_dict = sid_obj.polarity_scores(sentence)
        compound_score = sentiment_dict['compound']
        pos_score = sentiment_dict['pos']
        neu_score= sentiment_dict['neu']
        neg_score = sentiment_dict['neg']

        print(f"\nSentence: '{sentence}'")
        print("Scores:", sentiment_dict)


        total_compound_score += compound_score
        print("Sum of all compound_score :", total_compound_score)

        total_pos_score += pos_score
        print("Sum of all pos_score :", total_pos_score)

        total_neu_score += neu_score
        print("Sum of all neu_score :", total_neu_score)

        total_neg_score += neg_score
        print("Sum of all neg_score :", total_neg_score)

        average_of_compound_score = total_compound_score / len(data['product_reviews'])

        average_of_pos_score = total_pos_score / len(data['product_reviews'])

        average_of_neu_score = total_neu_score / len(data['product_reviews'])

        average_of_neg_score = total_neg_score / len(data['product_reviews'])


        print("Average compound_score :", average_of_compound_score)
        print("Average_of_pos_score:", average_of_pos_score)
        print("Average_of_neu_score:", average_of_neu_score)
        print("Average_of_neg_score:", average_of_neg_score)

        averagesum =average_of_pos_score+average_of_neg_score
        p=average_of_pos_score/averagesum
        l=p*100
        print("percentage of pos:",l )

        n = average_of_neg_score / averagesum
        c = n * 100
        print("percentage of neg:", c)

        if l>80:
            print("Product Good ")
        else:
            print("Product Bad")


        if compound_score >= 0.05:
            print("Overall Sentiment: Positive")
        elif compound_score <= -0.05:
            print("Overall Sentiment: Negative")
        else:
            print("Overall Sentiment: Neutral")




    driver.quit()

    return data
amn_single_prdct(url)
result = amn_single_prdct(url)
print("Total product reviews count:", len(result['product_reviews']))

