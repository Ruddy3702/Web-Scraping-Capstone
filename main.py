import os
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import TimeoutException, ElementClickInterceptedException
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.common.by import By

#KEEPING THIS IN SO YOU CAN TRY
ZILLOW_LINK = "https://appbrewery.github.io/Zillow-Clone/"
FORM_LINK= "https://docs.google.com/forms/d/e/1FAIpQLSdbdqi2xRbUmGWgmW_VrIhFq9Rx4Fld6sixsBoLEQaaEJhXeQ/viewform?usp=dialog"

# SETTING UP BEAUTIFULSOUP
params = {
    "User-Agent" : "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "Accept-Language": "en"
}
response = requests.get(url= ZILLOW_LINK, headers = params)
content = response.text
soup = BeautifulSoup(content, "html.parser")

addresses = soup.find_all(name="address")
address_list = [address.text.strip() for address in addresses]

all_links = soup.find_all(name= "a", class_= "StyledPropertyCardDataArea-anchor")
links_list = [link.get("href") for link in all_links]

rents = soup.find_all(name= "span", class_= "PropertyCardWrapper__StyledPriceLine")
rent_list = [price.get_text().replace("/mo", "").split("+")[0] for price in rents if "$" in price.text]

for i in range(len(address_list)):
    print(f" A house in {address_list[i]} for a price of {rent_list[i]} at {links_list[i]}")

#SETTING UP SELENIUM
user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)
chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
driver = webdriver.Chrome(options= chrome_options)
wait = WebDriverWait(driver, 10)

driver.get(url= FORM_LINK)

def fill_form():
    questions = wait.until(ec.presence_of_all_elements_located((By.CLASS_NAME, "M7eMe")))
    for i in range(len(questions)):
        answer_field = questions[i].find_element(By.XPATH, f'// *[ @ id = "mG61Hd"] / div[2] / div / div[2] / div[{i+1}] / div / div / div[2] / div / div[1] / div / div[1] / input')
        if "rent" in questions[i].text:
            answer_field.send_keys(rent_list[n])
        elif "Link" in questions[i].text:
            answer_field.send_keys(links_list[n])
        elif "address" in questions[i].text:
            answer_field.send_keys(address_list[n])

for n in range(len(addresses)):
    fill_form()
    submit = driver.find_element(By.XPATH, '//*[@id="mG61Hd"]/div[2]/div/div[3]/div[1]/div[1]/div/span/span')
    submit.click()

    next_response = wait.until(ec.presence_of_element_located((By.TAG_NAME, "a")))
    next_response.click()