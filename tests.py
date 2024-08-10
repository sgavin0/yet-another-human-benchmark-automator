import json
import time

from bs4 import BeautifulSoup
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains


class AdHelper:
    # helps us delete ads
    # I didn't want to make this a function because there is only one ad that ever pops up.
    # checking if the ad has been deleted before attempting to delete it is a little slower before it has been deleted,
    # and a lot faster after it has been deleted, because it saves us from running the try except
    ad_is_deleted = False

    def delete_ads(self, driver):
        if not self.ad_is_deleted:
            try:
                driver.find_element(By.XPATH, '//*[name()="svg" and @width="20px"]').click()
                self.ad_is_deleted = True
            except WebDriverException:
                pass


def click_start(driver):  # click the start button that is used in most tests
    ad_helper = AdHelper()
    ad_helper.delete_ads(driver)
    driver.find_element(By.CSS_SELECTOR, 'button.css-de05nr.e19owgy710').click()


def click_next(driver):  # click the next button that is used in some tests
    # yes, this has the same functionality as click_start. I use it for semantic reasons
    ad_helper = AdHelper()
    ad_helper.delete_ads(driver)
    driver.find_element(By.CSS_SELECTOR, 'button.css-de05nr.e19owgy710').click()


def click_save_score(driver):  # click the save score button that appears in every test after finishing a test
    ad_helper = AdHelper()
    ad_helper.delete_ads(driver)
    driver.find_element(By.CSS_SELECTOR, 'button.css-qm6rs9.e19owgy710').click()


"""
the functions to do all the tests
"""


def log_in(driver):  # log in to human benchmark
    with open("config.json", "r") as file:
        config = json.load(file)
    driver.get("https://humanbenchmark.com/login")
    inputs = driver.find_elements(By.TAG_NAME, "input")
    inputs[0].send_keys(config["username"])
    inputs[1].send_keys(config["password"])
    inputs[2].click()


def sign_up(driver):  # sign up for humanbenchmark
    with open("config.json", "r") as file:
        config = json.load(file)
    driver.get("https://humanbenchmark.com/signup")
    inputs = driver.find_elements(By.TAG_NAME, "input")
    inputs[0].send_keys(config["email"])
    inputs[1].send_keys(config["username"])
    inputs[2].send_keys(config["password"])
    inputs[3].send_keys(config["password"])
    inputs[4].click()


def aim_trainer_test(driver):
    driver.get("https://humanbenchmark.com/tests/aim")
    for i in range(31):
        target = driver.find_element(By.CSS_SELECTOR, 'div.css-1k4dpwl.e6yfngs0 div')
        driver.execute_script("""
            var element = arguments[0];
            element.style.width = '1px';  // Is this cheating?
            element.style.height = '1px'; // It by default is 0px 0px, so selenium can't interact with it otherwise
        """, target)
        target.click()
    click_save_score(driver)


def chimp_test(driver):
    ad_helper = AdHelper()

    with open("config.json", "r") as file:
        score = json.load(file)["chimp_test_score"]
    if score.isnumeric():
        score = int(score)
        if score < 4:
            score = 4  # lowest possible score
        elif score > 41:
            score = 41  # highest possible score
    else:
        score = 4

    driver.get("https://humanbenchmark.com/tests/chimp")

    for i in range(score - 4):
        click_next(driver)
        for j in range(i + 4):
            ad_helper.delete_ads(driver)
            driver.find_element(By.XPATH, f'//div[@data-cellnumber="{j + 1}"]').click()
    # intentionally fail because the goal score has been reached
    for i in range(3):
        if score >= 41:
            break
        if i != 3:
            click_next(driver)
        ad_helper.delete_ads(driver)
        driver.find_element(By.XPATH, '//div[@data-cellnumber="2"]').click()

    click_save_score(driver)


def number_memory_test(driver):
    ad_helper = AdHelper()

    with open("config.json", "r") as file:
        score = json.load(file)["number_memory_score"]
    if score.isnumeric():
        score = int(score)
        if score == 0:
            score = 1  # lowest possible score
    else:
        score = 1

    driver.get("https://humanbenchmark.com/tests/number-memory")
    click_start(driver)

    for i in range(score - 1):
        number = driver.find_element(By.CSS_SELECTOR, 'div.big-number, div.big-number.smaller').text
        # bandaid fix: for some reason, if we leave this test in the background, the text just won't load for some
        # reason. this stalls the test until the text loads (which isn't until chrome is pulled to the front manually).
        if number == "":
            driver.find_element(By.CSS_SELECTOR, 'div.big-number, div.big-number.smaller').click()
            number_memory_test(driver)
            return
        while True:
            try:
                driver.find_element(By.CSS_SELECTOR, 'div.big-number, div.big-number.smaller')
            except WebDriverException:
                ad_helper.delete_ads(driver)
                driver.find_element(By.XPATH, "//input[@type='text']").send_keys(number)
                click_next(driver)
                click_next(driver)
                break
    # intentionally fail because the goal score has been reached
    while True:
        try:
            driver.find_element(By.CSS_SELECTOR, 'div.big-number, div.big-number.smaller')
        except WebDriverException:
            ad_helper.delete_ads(driver)
            driver.find_element(By.XPATH, "//input[@type='text']").send_keys("e")
            click_next(driver)
            break
    click_save_score(driver)


def reaction_time_test(driver):
    driver.get("https://humanbenchmark.com/tests/reactiontime")

    # there is no start button, this is how we start the reaction test
    driver.find_element(By.CSS_SELECTOR, "div.anim-slide-fade-in").click()
    do_next_iter = True
    while do_next_iter:
        try:
            driver.find_element(By.CSS_SELECTOR, "div.view-go").click()
            driver.find_element(By.CSS_SELECTOR, "div.anim-slide-fade-in").click()
        except WebDriverException:
            # this is done in a weird way for the purpose of speed
            # driver.find_elements(By.CSS_SELECTOR, 'button.css-qm6rs9.e19owgy710') will be [] unless the test is over
            # so unless the test is over, we do this loop for 0 iterations and go back to while_do_next_iter
            for e in driver.find_elements(By.CSS_SELECTOR, 'button.css-qm6rs9.e19owgy710'):
                e.click()
                click_save_score(driver)
                do_next_iter = False
                break  # driver.find_elements(By.CSS_SELECTOR, 'button.css-qm6rs9.e19owgy710') is two elements long


def sequence_memory_test(driver):
    ad_helper = AdHelper()

    with open("config.json", "r") as file:
        score = json.load(file)["sequence_memory_score"]
    if score.isnumeric():
        score = int(score)
        if score == 0:
            score = 1  # lowest possible score
    else:
        score = 1

    driver.get("https://humanbenchmark.com/tests/sequence")
    click_start(driver)

    for i in range(score - 1):
        sequence = []
        while True:  # get the sequence
            if driver.find_elements(By.CSS_SELECTOR, "div.square.active"):
                element = driver.find_element(By.CSS_SELECTOR, "div.square.active")
                sequence.append(element)
                try:
                    while driver.find_element(By.CSS_SELECTOR, "div.square.active").location == element.location:
                        pass
                except WebDriverException:
                    break
                if len(sequence) > i:
                    break
        for element in sequence:  # click the elements in the sequence
            ad_helper.delete_ads(driver)
            element.click()
    # intentionally fail because the goal score has been reached
    while not driver.find_elements(By.CSS_SELECTOR, "div.square.active"):
        pass
    element = driver.find_element(By.CSS_SELECTOR, "div.square:not(.active)")
    while True:
        if not driver.find_elements(By.CSS_SELECTOR, "div.square.active"):
            break
    ad_helper.delete_ads(driver)
    element.click()

    click_save_score(driver)


def typing_test(driver):
    driver.get("https://humanbenchmark.com/tests/typing")
    page_source = driver.page_source  # I tried using selenium to get the text prompt, but it was super slow
    soup = BeautifulSoup(page_source, "html.parser")
    letter_elements = soup.find_all("span", class_="incomplete")
    text_prompt = ""
    for letter_element in letter_elements:
        text_prompt += str(letter_element)[-8:-7]
    actions = ActionChains(driver)
    actions.send_keys(text_prompt).perform()
    click_save_score(driver)


def verbal_memory_test(driver):
    ad_helper = AdHelper()

    def click_seen():  # click the seen button
        driver.find_element(By.XPATH,
                            '//button[contains(@class, "css-de05nr") and contains(@class, "e19owgy710") '
                            'and text()="SEEN"]').click()

    def click_new():  # click the new button
        driver.find_element(By.XPATH,
                            '//button[contains(@class, "css-de05nr") and contains(@class, "e19owgy710") '
                            'and text()="NEW"]').click()

    with open("config.json", "r") as file:
        score = json.load(file)["verbal_memory_score"]
    if score.isnumeric():
        score = int(score)
    else:
        score = 0
    driver.get("https://humanbenchmark.com/tests/verbal-memory")
    time.sleep(0.5)  # the start button takes about half a second to fade in in this test for some reason
    click_start(driver)

    words = []
    for i in range(score):
        current_word = driver.find_element(By.XPATH, '//div[@class="word"]').text
        if current_word in words:
            ad_helper.delete_ads(driver)
            click_seen()
        else:
            words.append(current_word)
            ad_helper.delete_ads(driver)
            click_new()
    # intentionally fail because the goal score has been reached
    for i in range(3):
        current_word = driver.find_element(By.XPATH, '//div[@class="word"]').text
        if current_word in words:
            click_new()
        else:
            words.append(current_word)
            click_seen()

    click_save_score(driver)


def visual_memory_test(driver):
    ad_helper = AdHelper()

    with open("config.json", "r") as file:
        score = json.load(file)["visual_memory_score"]
    if score.isnumeric():
        score = int(score)
        if score == 0:
            score = 1  # lowest possible score
    else:
        score = 1

    driver.get("https://humanbenchmark.com/tests/memory")
    click_start(driver)

    for i in range(score - 1):
        while True:
            if driver.find_elements(By.CSS_SELECTOR, "div.active.css-lxtdud.eut2yre1"):
                elements = driver.find_elements(By.CSS_SELECTOR, "div.active.css-lxtdud.eut2yre1")
                while driver.find_elements(By.CSS_SELECTOR, "div.active.css-lxtdud.eut2yre1"):
                    pass
                for element in elements:
                    ad_helper.delete_ads(driver)
                    element.click()
                while driver.find_elements(By.CSS_SELECTOR, "div.active.css-lxtdud.eut2yre1"):
                    pass
                break
    # intentionally fail because the goal score has been reached
    for i in range(3):
        while True:
            if driver.find_elements(By.CSS_SELECTOR, "div.active.css-lxtdud.eut2yre1"):
                elements = driver.find_elements(By.CSS_SELECTOR, "div.css-lxtdud.eut2yre1:not(.active)")
                while driver.find_elements(By.CSS_SELECTOR, "div.active.css-lxtdud.eut2yre1"):
                    pass
                ad_helper.delete_ads(driver)
                elements[0].click()
                elements[1].click()
                elements[2].click()
                while driver.find_elements(By.CSS_SELECTOR, "div.active.error.css-lxtdud.eut2yre1"):
                    pass
                break

    while driver.find_elements(By.CSS_SELECTOR, "div.css-lxtdud.eut2yre1"):
        pass
    click_save_score(driver)


def play_all_tests(driver):
    aim_trainer_test(driver)
    chimp_test(driver)
    number_memory_test(driver)
    reaction_time_test(driver)
    sequence_memory_test(driver)
    typing_test(driver)
    verbal_memory_test(driver)
    visual_memory_test(driver)
