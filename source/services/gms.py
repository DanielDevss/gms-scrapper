from playwright.sync_api import sync_playwright, Page, Locator
from source.models.gms.place import Place, Review
from playwright_stealth import Stealth
from typing import List
from source.events.events import bus
import secrets, random, re

# region Get Places
def scrapePlaces (query: str, operation_id: str = None) -> List[Place]:

    if operation_id is None:
        operation_id = secrets.token_hex(16)
    search = { "operation": operation_id, "query": query }
    bus.publish('init_search', search)

    try:
        with Stealth().use_sync(sync_playwright()) as p:
            places = []
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            page.goto("https://www.google.com/maps")

            inputSearch = page.locator("input[name='q']")
            inputSearch.click()
            delay(page, 500, 1500)
            inputSearch.press_sequentially(query, delay=100)
            delay(page, 1000, 2000)
            inputSearch.press("Enter")
            delay(page, 2000, 4000)
            scrollToEnd(page)
            delay(page, 1000, 3000)
            articles = page.get_by_role("article")
            places = extractPlaceData(articles, page, operation_id)
            delay(page, 1000, 2000)

            browser.close()
            bus.publish('finish_search', {"operation": operation_id})

            return places
    except Exception as e:
        error_msg = str(e)
        print(f"[{operation_id}] - Error durante scraping: {error_msg}")
        bus.publish('finish_search', {"operation": operation_id, "error": error_msg})
        return []

# region Get First Info
def extractPlaceData (element: Locator, page: Page, operation_id: str):
    places = []

    for i in range(element.count()):
        article = element.nth(i)
        elementTitle = article.locator(".fontHeadlineSmall")
        stars, reviews = extractRating(article)
        place = Place(
            operation=operation_id,
            title=elementTitle.inner_text(),
            mapUrl=article.locator("a").first.get_attribute("href"),
            stars=stars,
            reviews=reviews
        )
        delay(page, 1000, 1500)
        article.locator('a').first.click()
        delay(page, 1000, 1500)
        place = scrapeDetail(place, page)
        places.append(place)

        bus.publish("place_found", place)

    return places

# region Scraper Place Detail
def scrapeDetail (place: Place, page: Page) -> Place:

    phoneEl = page.locator("button[data-item-id*='phone:tel:']")
    imageEl = page.locator("button[jsaction*='heroHeaderImage'] img")
    addressEl = page.locator("button[data-item-id='address']")
    websiteEl = page.locator("a[aria-label*='Sitio web:'][data-tooltip='Abrir el sitio web']")

    phone = phoneEl.get_attribute("data-item-id") if phoneEl.count() > 0 else None
    imageUrl = imageEl.get_attribute("src") if imageEl.count() > 0 else None
    address = addressEl.get_attribute("aria-label") if addressEl.count() > 0 else None
    website = websiteEl.get_attribute("href") if websiteEl.count() > 0 else None

    scrapeComments(page, place)

    place.phone = phone.replace("phone:tel:", "") if phone else None
    place.imageUrl = imageUrl
    place.address = address
    place.website = website

    delay(page, 1000, 1500)
    return place

# region Extract Rating
def extractRating(article: Locator) -> tuple[float, int]:
    starElement = article.locator("span[aria-label*='estrellas']")
    
    if starElement.count() == 0:
        return 0.0, 0
    
    ariaLabel = starElement.get_attribute("aria-label")
    if not ariaLabel:
        return 0.0, 0
    
    match = re.search(r"([\d.,]+)\s*estrellas?\s*\(?([\d.,]+)\)?", ariaLabel)
    if not match:
        return 0.0, 0
    
    stars_raw, reviews_raw = match.groups()
    stars = float(stars_raw.replace(",", "."))
    reviews = int(re.sub(r"[^\d]", "", reviews_raw))
    
    return stars, reviews

# region Scroll To End
def scrollToEnd (page: Page, maxAttempts=10):
    quantityPrevius = 0
    locator = page.locator('[role="feed"]')
    box = locator.bounding_box()
    page.mouse.move(box["x"] + box["width"]/2, box["y"] + box["height"]/2)

    for _ in range(maxAttempts):
        page.mouse.wheel(0, random.randint(500, 800))
        delay(page, 1000, 2000)
        quantityCurrent = page.get_by_role("article").count()
        if quantityCurrent == quantityPrevius:
            break
        quantityPrevius = quantityCurrent

    return quantityPrevius


# region Scraper Comments
def scrapeComments (page: Page, place: Place):
    buttonReviews = page.locator("button[role='tab'][aria-label*='Revisiones']")

    if buttonReviews.count() == 0:
        return
    
    buttonReviews.click()
    delay(page, 800, 1400)

    scrollableElement = page.locator("div[role='main']")
    if scrollableElement.count() == 0:
        return
    
    delay(page, 500, 1000)
    scrollingComents(page)
    delay(page, 500, 1000)

    reviews = page.locator("div[data-review-id]")
    if reviews.count() == 0:
        return
    
    comments = []
    seend_ids = set()

    for i in range(reviews.count()):
        review = reviews.nth(i)
        reviewId = review.get_attribute("data-review-id")

        if reviewId in seend_ids:
            continue

        seend_ids.add(reviewId)
        buttonShowMore = review.locator("button[aria-label='Ver más'][data-review-id]").first
        
        if buttonShowMore.count() > 0:
            buttonShowMore.scroll_into_view_if_needed()
            delay(page, 300, 600)
            buttonShowMore.click()
            delay(page, 300, 600)

        comment = extractCommentData(review)
        comments.append(comment)
        delay(page, 400, 1000)
    
    place.comments = comments

# region extract Comment Data
def extractCommentData (review: Locator):
    contentElement = review.locator("div div span.wiI7pd")
    nameElement = review.locator("div.fontTitleMedium")
    starsElement = review.locator("span[role='img'][aria-label*='estrella']")

    starsAriaLabel = starsElement.get_attribute("aria-label") if starsElement.count() > 0 else None
    starsMatch = re.search(r"[\d.,]+", starsAriaLabel) if starsAriaLabel else None

    stars = float(starsMatch.group().replace(",", ".")) if starsMatch else 0.0
    name = nameElement.inner_text() if nameElement.count() > 0 else None
    content = contentElement.inner_text() if contentElement.count() > 0 else None
    reviewId = review.get_attribute("data-review-id")

    return Review(id=reviewId, name=name, content=content, stars=stars)
    
        
# region Scrolling Comments
def scrollingComents (page: Page, maxAttempts=10):
    quantityPrevius = 0
    locator = page.locator("div[role='main']")
    box = locator.last.bounding_box()
    page.mouse.move(box["x"] + box["width"]/2, box["y"] + box["height"]/2)

    for _ in range(maxAttempts):
        page.mouse.wheel(0, random.randint(500, 800))
        delay(page, 1000, 2000)
        quantityCurrent = page.locator("div[data-review-id]").count()
        if quantityCurrent == quantityPrevius:
            break
        
        quantityPrevius = quantityCurrent
    
# region Random delay
def delay (page: Page, min_ms=1000, max_ms=3000):
    time = random.randint(min_ms, max_ms)
    page.wait_for_timeout(time)
    