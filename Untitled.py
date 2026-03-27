import src.settings.config as conf
from src.settings.logger import logger
from src.utils.selenium_utils import util_sel
from src.utils.comparator import comparator
from datetime import datetime
import time
import regex as re
from selenium.webdriver.common.by import By
class DenmarkJob:
    def __init__(self):
        self.output_data = {}

        self.mapped_keys = {
            "DUNS": "",
            "OrgID1": "OrgID",
            "OrgType1": "Org Type",
            "OperStatus": "Operating Status",
            "BusinessName": "Business Name",
            "RegBusinessName": "",
            "RegStrNum": "",
            "RegStrName": "",
            "RegAddr1": "",
            "RegAddr2": "",
            "RegAddr3": "",
            "RegAddr4": "",
            "RegTown": "",
            "RegTerritory": "",
            "RegPost": "",
            "RegCountry": "",
            "PrimAddr1": "Primary Address 1",
            "PrimAddr2": "Primary Address 2",
            "PrimTown": "Primary Town",
            "PrimTerritory": "Primary Territory",
            "PrimPost": "Primary Postal Code",
            "PrimCountry": "Primary Country",
            "IndustryCdDesc": "Industry Code Description",
            "MostSeniorPrin": "Most Senior Principal",
            "MostSeniorTitle": "",
            "IncorpDate": "",
            "FoundedYear": "Founded Year",
            "DetLegForm": "Legal Form",
            # Additional keys can be added here as needed
        }

    def main(self, input_data, config_data):
        output_data_status = self.set_output_data(input_data=input_data)
        logger.info(f"output data contextual view status: {output_data_status}")
        extraction_input_token, extraction_output_token, captcha_input_token, captcha_output_token = 0, 0, 0, 0

        if not input_data:
            self.output_data["Error Message"] = "Failed due to input data not passed"
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to input data not found"},
                self.output_data,
            )

        if not config_data:
            self.output_data["Error Message"] = "Failed due to config not available"
            return False, {"D&B_BusinessIdentity": "Failed due to config"}, self.output_data
        
        registry_links = config_data.get("strregistrylinks", [])
        registry_links = [link.strip() for link in registry_links.split("|") if link.strip()]

        for registry_link_index, registry_link in enumerate(registry_links):
            website_status, website_status_code, website_message = util_sel.get_website(
                url=registry_link
            )
            if (not website_status) and (website_status_code != 200):
                # error_insert_status = err.error_generator(
                #     error_code=website_status_code,
                #     error_reason_params={
                #         "url": row["strProceedingURLs"],
                #         "exception": website_message,
                #     },
                # )
                # logger.error(
                #     f"Error insertion status for {website_status_code}"
                # )
                self.output_data["Error Message"] = "Failed due to issue in accessing the website"            
                return (
                    False,
                    {"D&B_BusinessIdentity": "Failed due to issue in accessing the website"},
                    self.output_data,
                )
            logger.info(
                f"Website Status: {website_status}, Status Code: {website_status_code}, Message: {website_message}"
            )
            time.sleep(2)
    # Handle captcha after accessing the registry link
        captcha_status, captcha_message, captcha_input_token, captcha_output_token = util_sel.captcha_solver_2(
            captcha_element_selector=config_data.get("strcaptchaelementselector", ""),
            captcha_answer_selector=config_data.get("strcaptchaboxselector", "")
        )

        if not captcha_status:
            logger.error(captcha_message)
            self.output_data["Error Message"] = "Failed due to captcha not solved"
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to captcha not solved"},
                self.output_data,
            )
        logger.info(f"Captcha solved successfully: {captcha_message}")

        # Prepare search items from input data
        search_items = [
                str(input_data.get("OrgID1", "")).strip(),
                # input_data.get("BusinessName", "").strip(),
        ]
        time.sleep(2)

        search_box_selectors_list = config_data.get("strsearchboxselector", "").split("|")
        search_box_selectors = [selector.strip() for selector in search_box_selectors_list if selector.strip()]
        if not search_box_selectors:
            logger.error("No valid search box selectors found")
            self.output_data["Error Message"] = "Failed due to no valid search box selectors"
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to no valid search box selectors"},
                self.output_data,
            )
        search_status, search_message = util_sel.input_search(
                    search_box_selectors=search_box_selectors,
                    search_values=search_items,
                )
        logger.info(f"Click status: {search_status}, Message: {search_message}")

       # Click the search button
        search_button_selector = config_data.get("strsearchbuttonselector")
        try:
            click_status, click_message = util_sel.btn_click_here(clickable_element_selector=search_button_selector)
        except Exception as e:
            logger.error(f"Error clicking search button: {e}")
            self.output_data["Error Message"] = "Failed due to search button click error"
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to search button click error"},
                self.output_data,
            )
        time.sleep(5)
        data_collected_from = [str(util_sel.driver.current_url)]
        logger.info(f"Data collected from: {str(util_sel.driver.current_url)}")

        if input_data.get("OrgID1", "") in conf.DB_VALIDATION_LIST:
            self.output_data["Comments"] = "OrgID1 is empty in Input"
            return (
                True,
                {"D&B_BusinessIdentity": "Succeeded, but OrgID1 is not provided"},
                self.output_data,
            )
        if not search_box_selectors_list or not search_items:
            self.output_data["Error Message"] = "Failed due to search box selectors or search values not provided"
            self.output_data["Comments"] = "Search box selectors or search values not found in config"
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to search box selectors or search values not provided"},
                self.output_data,
            )
        # Click the search button using the selector from config
        search_button_selector = config_data.get(
                "strsearchbuttonselector")
        try:
                click_status, click_message = util_sel.btn_click_here(
                    clickable_element_selector=search_button_selector
                )
                if not click_status:
                    logger.error(f"Error clicking search button: {click_message}")
                    self.output_data["Error Message"] = (
                        "Failed due to search button click error"
                    )
                    return (
                        False,
                        {"D&B_BusinessIdentity": "Failed due to search button click error"},
                        self.output_data,
                    )
        except Exception as exc:
                logger.error(f"Exception occurred while clicking search button: {exc}")
                self.output_data["Error Message"] = (
                    "Failed due to exception during search button click"
                )
                return (
                    False,
                    {"D&B_BusinessIdentity": "Failed due to exception during search button click"},
                    self.output_data,
                )
        time.sleep(5)

        # Check if search items are valid
        if not search_items or not search_items[0]:
            self.output_data["Error Message"] = "Failed due to OrgID1 not provided"
            self.output_data["Comments"] = "OrgID1 is empty in Input"
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to OrgID1 not provided"},
                self.output_data,
            )
        if input_data.get("OrgID1", "") in conf.DB_VALIDATION_LIST:
            self.output_data["Comments"] = "OrgID is empty in Input"
            return (
                True,
                {"D&B_BusinessIdentity": "Succeeded, but OrgID1 is not provided"},
                self.output_data,
            )
        search_button = util_sel.driver.find_element(By.CSS_SELECTOR, ".button.button-unstyled.search-btn")
        search_button.click()
        time.sleep(2)

        data_collected_from.append(str(util_sel.driver.current_url))
        logger.info(f"Data collected from: {str(util_sel.driver.current_url)}")

        error_code, response, input_token, output_token = util_sel.get_config(
            model_id=1,
            prompt_name=conf.DENMARK_PROMPTS_LIST[0],
            prompt_category="extract_denmark_metadata",
        )
        extraction_input_token = extraction_input_token + input_token
        extraction_output_token = extraction_output_token + output_token
        self.output_data["Extraction Input Token"] = extraction_input_token
        self.output_data["Extraction Output Token"] = extraction_output_token
        # Log token counts
        logger.info(f"Input tokens: {input_token}, Output tokens: {output_token}")
        if error_code != 200:
            self.output_data["Error Message"] = (
                f"Failed due to metadata extraction using LLM for level-{registry_link_index + 1}"
            )
            return (
                False,
                {"D&B_BusinessIdentity": "Failed due to metadata extraction using LLM"},
                self.output_data,
            )
        if "Error Status" in response.keys():
            if str(response.get("Error Status", "")).lower().strip() == "true":
                if str(response.get("Error Message", "")).lower().strip() not in [
                    "does not record active taxes",
                    "no registra impuestos activos",
                ]:
                    self.output_data["Error Message"] = str(response.get("Error Message", ""))
                    self.output_data["Comments"] = "No results found for given OrgId"
                    return (
                        True,
                        {
                            "D&B_BusinessIdentity": "Failed due to error message reached on search result"
                        },
                        self.output_data,
                    )
        response["Org Type"] = "CVR-no (DK)"
        if response.get("Founded Year", "") not in conf.DB_VALIDATION_LIST:
            try:
                date_obj = datetime.strptime(response.get("Founded Year"), "%Y-%m-%d")
                year = date_obj.year
                logger.info(
                    f"Founded Year extracted from -> {response.get("Founded Year")} is {year}"
                )
                response["Founded Year"] = str(year)
            except Exception as e:
                logger.error(f"Got the following exception: {str(e)}")
                logger.error(
                    f"While trying to convert 'Founded Year'({response.get("Founded Year")})"
                )
        elif not input_data.get("OrgID1", ""):
            logger.info("OrgID1 is empty, moving to next OrgID if available.")
            self.output_data["Comments"] = "OrgID is empty in Input"
            return (
                False,
                {
                    "D&B_BusinessIdentity": "OrgID1 is empty, moving to next OrgID if available."
                },
                self.output_data,
            )
        else:
            if input_data.get("OrgID1", "") and response.get("OrgID", ""):
                if input_data.get("OrgID1") != response.get("OrgID", ""):
                    logger.info(
                        f"OrgID1 from input: {input_data.get('OrgID1')} does not match with OrgID from response: {response.get('OrgID')}"
                        )
                    self.output_data["Comments"] = "OrgID format is invalid in Input"
                    return (
                        False,
                        {"D&B_BusinessIdentity": "OrgID format is invalid in Input"},
                        self.output_data,
                    )
        format_status = self.output_formatter(response_data=response)
        self.output_data["Comments"] = "Automation Completed"

        if not format_status:
            logger.error(f"Error occured while formatting -> {response}")

        logger.info(f"Output Formatting Status: {format_status}")

        self.output_data["Registry_URL"] = " | ".join(data_collected_from)
        self.output_data["Error Message"] = ""
        self.output_data["Extraction Input Token"] = extraction_input_token
        self.output_data["Extraction Output Token"] = extraction_output_token
        self.output_data["Captcha Input Token"] = captcha_input_token
        self.output_data["Captcha Output Token"] = captcha_output_token

        # Ensure OrgID is the same in output
        self.output_data["OrgID1"] = input_data.get("OrgID1", "")
        self.output_data["OrgID"] = response.get("OrgID", "")

        if not self.output_data.get("OrgID", ""):
            self.output_data["Comments"] = "OrgID is empty in Response"
            return (
                False,
                {"D&B_BusinessIdentity": "OrgID is empty in Response"},
                self.output_data,
            )

        return True, {"D&B_BusinessIdentity": "Succeeded"}, self.output_data
denmark_job = DenmarkJob()
