import pandas as pd
import os
from src.settings.logger import logger
import src.settings.config as conf
from src.jobs.countries.belgium import belgium_job
from src.jobs.countries.argentina import argentina_job
from src.jobs.countries.chile import chile_job
from src.jobs.countries.portugal import portugal_job
from src.jobs.countries.bosnia import bosnia_job
from src.jobs.countries.germany import germany_job
from src.jobs.countries.taiwan import taiwan_job
from src.jobs.countries.chile import chile_job
from src.jobs.countries.portugal import portugal_job
from src.jobs.countries.bosnia import bosnia_job
from src.jobs.countries.germany import germany_job
from src.jobs.countries.taiwan import taiwan_job
from src.jobs.countries.southafrica import southafrica_job
from src.jobs.countries.australia import australia_job
from src.jobs.countries.vietnam import vietnam_job  
from src.jobs.countries.denmark import denmark_job
from datetime import datetime
import time
import sys

sys.argv.append("denmark")
def fetch_input_details(filepath):
    """
    fetch_input_details into a list of lists.

    Args:
        filepath: The path to the Excel file.

    Returns:
        A list of lists representing the data from the Excel file, or None if there's an error.
        Returns an empty list if the file is empty or has no data.
        Raises TypeError if input is not a string.
    """

    if not isinstance(filepath, str):
        raise TypeError("Input filepath must be a string.")

    try:
        # Read the Excel file into a Pandas DataFrame. 
        #  Crucially, handle potential errors if the file is empty or has no data.
        df = pd.read_excel(filepath)

        if df.empty:
            return []  # Return empty list if the DataFrame is empty

        # Convert the DataFrame to a list of lists.  This is more robust than to_numpy()
        # because it handles potential mixed data types.
        df.fillna("", inplace=True)
        data_dict = df.to_dict(orient="records")
        return data_dict

    except FileNotFoundError:
        logger.error(f"Error: File not found at {filepath}")
        return None
    except pd.errors.EmptyDataError:
        logger.error(f"Error: File at {filepath} is empty or has no data.")
        return []
    except Exception as e:
        logger.error(f"An error occurred: {e}")
        return None


def generate_output(
    output_data,
    file_name=conf.form_dir(conf.CURRENT_WDIR, f"{str(sys.argv[1]).lower().strip()}_output.xlsx"),
):
    # Check if the file exists
    file_exists = os.path.isfile(file_name)
    column_dtypes = {
        "DUNS": int,
        "OrgID1": int,
        "OrgType1": object,
        "OrgID2": int,
        "OrgType2": object,
        "OrgID3": int,
        "OrgType3": object,
        "OrgID4": int,
        "OrgType4": object,
        "OperStatus": object,
        "CompURL": object,
        "BusinessName": object,
        "RegBusinessName": object,
        "Tradestyle": object,
        "RegStrNum": object,
        "RegStrName": object,
        "RegAddr1": object,
        "RegAddr2": object,
        "RegAddr3": object,
        "RegAddr4": object,
        "RegTown": object,
        "RegTerritory": object,
        "RegCounty": object,
        "RegPost": int,
        "RegCountry": object,
        "PrimStrNum": object,
        "PrimStrName": object,
        "PrimAddr1": object,
        "PrimAddr2": object,
        "PrimTown": object,
        "PrimTerritory": object,
        "PrimCounty": object,
        "PrimPost": int,
        "PrimCountry": object,
        "CntryAccessCd": int,
        "Phone": int,
        "IndustryCode": int,
        "IndustryCdDesc": object,
        "MostSeniorPrin": object,
        "MostSeniorTitle": object,
        "IncorpDate": object,
        "FoundedYear": object,
        "EmpConsolidated": object,
        "EmpLocationTot": object,
        "EmpHQ": object,
        "SalesLocalCurr": object,
        "DetLegForm": object,
        "LocationType": object,
        "StockTicker": object,
        "LastUpdateDate": object,
        "PrimRegAddrInd": object,
        "TelUnreachInd": object,
    }
    headers = [
        "DUNS", "OrgID1", "OrgID1_Captured", "OrgID1_Compared", "OrgID1_Score", "OrgType1", "OrgType1_Captured", "OrgType1_Compared", "OrgType1_Score",
        "OrgID2", "OrgType2", "OrgID3", "OrgType3", "OrgID4", "OrgType4",
        "OperStatus", "OperStatus_Captured", "OperStatus_Compared", "OperStatus_Score",
        "CompURL", "BusinessName", "BusinessName_Captured", "BusinessName_Compared", "BusinessName_Score",
        "RegBusinessName", "Tradestyle", "RegStrNum", "RegStrName", "RegAddr1", "RegAddr2", "RegAddr3", "RegAddr4",
        "RegTown", "RegTerritory", "RegCounty", "RegPost", "RegCountry",
        "PrimStrNum", "PrimStrName",
        "PrimAddr1", "PrimAddr1_Captured", "PrimAddr1_Compared", "PrimAddr1_Score",
        "PrimAddr2", "PrimAddr2_Captured", "PrimAddr2_Compared", "PrimAddr2_Score",
        "PrimTown", "PrimTown_Captured", "PrimTown_Compared", "PrimTown_Score",
        "PrimTerritory", "PrimTerritory_Captured", "PrimTerritory_Compared", "PrimTerritory_Score",
        "PrimCounty", "PrimPost", "PrimPost_Captured", "PrimPost_Compared", "PrimPost_Score",
        "PrimCountry", "PrimCountry_Captured", "PrimCountry_Compared", "PrimCountry_Score",
        "CntryAccessCd", "Phone", "IndustryCode", "IndustryCdDesc", "IndustryCdDesc_Captured", "IndustryCdDesc_Compared", "IndustryCdDesc_Score",
        "MostSeniorPrin", "MostSeniorPrin_Captured", "MostSeniorPrin_Compared", "MostSeniorPrin_Score",
        "MostSeniorTitle", "IncorpDate", "FoundedYear", "FoundedYear_Captured", "FoundedYear_Compared", "FoundedYear_Score",
        "EmpConsolidated", "EmpLocationTot", "EmpHQ", "SalesLocalCurr",
        "DetLegForm", "DetLegForm_Captured", "DetLegForm_Compared", "DetLegForm_Score",
        "LocationType", "StockTicker", "LastUpdateDate", "PrimRegAddrInd", "TelUnreachInd",
        "Registry_URL", "Captcha_Success_Appearences", "Error Message", "Extraction Input Token", "Extraction Output Token",
        "Extraction - LLM Model", "Captcha Input Token", "Captcha Output Token", "Captcha Resolver - LLM Model",
        "Start Time", "End Time", "Duration", "Comments"
    ]

    # Prepare the data for DataFrame
    row_data = {header: output_data.get(header, "") for header in headers}
    row_data.update({data: "" for data, value in row_data.items() if "_Compared" in data and value in conf.DB_VALIDATION_LIST})
    row_data.update({data: 0 for data, value in row_data.items() if "_Score" in data and value in conf.DB_VALIDATION_LIST})

    # Format date fields as strings (YYYY-MM-DD) if present
    for date_field in ["IncorpDate", "LastUpdateDate", "FoundedYear"]:
        if row_data.get(date_field):
            try:
                row_data[date_field] = str(row_data[date_field])
            except Exception:
                row_data[date_field] = str(row_data[date_field])

    # Create a DataFrame
    df = pd.DataFrame([row_data])

    for col in df.columns:
        if col in column_dtypes.keys():
            try:
                df[col] = df[col].astype(column_dtypes.get(col))
            except Exception:
                pass
        elif "_score" in col.lower():
            df[col] = df[col].astype(float)
        else:
            df[col] = df[col].astype(object)

    if file_exists:
        # Append to existing Excel file
        with pd.ExcelWriter(
            file_name, engine="openpyxl", mode="a", if_sheet_exists="overlay"
        ) as writer:
            df.to_excel(
                writer,
                index=False,
                header=False,
                startrow=writer.sheets["Sheet1"].max_row,
                sheet_name="Sheet1",
            )
    else:
        # Create a new Excel file
        with pd.ExcelWriter(file_name, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, header=True, sheet_name="Sheet1")
        with pd.ExcelWriter(file_name, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, header=True, sheet_name="Sheet1")
            # Freeze the header row
            workbook = writer.book
            worksheet = writer.sheets["Sheet1"]
            worksheet.freeze_panes = "A2"  # Freeze the first row

    return True

 
def check_for_xlsx_file(country_name, get_config= False):
    if get_config:
        config_data = fetch_input_details(conf.form_dir(conf.DNB_INPUTS_FOLDER_PATH, "config.xlsx"))
        if config_data:
            data= next((d for d in config_data if d.get("strcountry") == country_name), None)
            return data
        return []
    # List all files in the specified folder
    try:
        files = os.listdir(conf.DNB_INPUTS_FOLDER_PATH)
    except FileNotFoundError:
        logger.error(f"The folder path '{conf.DNB_INPUTS_FOLDER_PATH}' does not exist.")
        return []

    # Check for .xlsx files containing "abc" in their names
    for file in files:
        if file.lower().strip().endswith(".xlsx") and country_name in file.lower().strip():
            logger.info(f"Found file: {file}")
            return conf.form_dir(conf.DNB_INPUTS_FOLDER_PATH, file)

    logger.error("No matching .xlsx file found.")
    return []


def logger_output_marking(input_data, job_status, job_message, output_data, orgId1):

    logger.info(f"'job_message' -> {job_message}")
    if output_data:
        if job_status:
            output_status = generate_output(output_data=output_data.copy())
            logger.info(f"Output generation status: {output_status}")
            logger.info(f"Output generation success for orgid: {orgId1}")
        else:
            output_status = generate_output(
                output_data=output_data.copy(),
                file_name=conf.form_dir(
                    conf.CURRENT_WDIR, f"{str(sys.argv[1]).lower().strip()}_output_failed.xlsx"
                ),
            )
            logger.info(f"failed organization _id: {output_status}")
            logger.info(f"output generation failed for  orgid: {orgId1}")
    return True


def main():   
    input_filepath = check_for_xlsx_file(country_name= str(sys.argv[1]).lower().strip())
    input_data = fetch_input_details(input_filepath)
    config_data = check_for_xlsx_file(
        country_name=str(sys.argv[1]).lower().strip(), get_config=True
    )

    util_sel.driver = util_sel.chrome_driver_setup()
    
    if not util_sel.driver:
        logger.error("Issue in creating 'chromedriver'")
        sys.exit()


    logger.info(f"Creating output working dir for.... {str(sys.argv[1]).lower().strip()}")
    conf.CURRENT_WDIR = conf.form_dir(conf.CURRENT_WDIR, str(sys.argv[1]).lower().strip())
    os.makedirs(conf.CURRENT_WDIR, exist_ok=True)
    logger.info(f"Output working dir created for.... {str(sys.argv[1]).lower().strip()}")

    country_handlers = {
        "belgium": belgium_job,
        "argentina": argentina_job,
        "chile": chile_job,
        "germany": germany_job,
        "portugal": portugal_job,
        "bosnia": bosnia_job,
        "taiwan": taiwan_job,
        "southafrica": southafrica_job,
        "australia": australia_job,
        "vietnam": vietnam_job,
        "denmark": denmark_job,
    }

    country = str(sys.argv[1]).lower().strip()
    if country not in country_handlers:
        logger.error("country not Present in country_handlers")
        sys.exit()

    country_req_new_driver = [
        "germany"
    ]  # Add countries that require a new driver instance every time

    logger.info("Job orchestration started...")
    for each_data in input_data:
        start_time = time.time()
        try:
            job_status, job_message, output_data = country_handlers[country].main(
                each_data, config_data
            )
            end_time = time.time()
            duration = end_time - start_time
            output_data["Start Time"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(start_time))
            output_data["End Time"] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(end_time))
            hours, rem = divmod(duration, 3600)
            minutes, seconds = divmod(rem, 60)
            output_data["Duration"] = f"{int(hours):02d}:{int(minutes):02d}:{int(seconds):02d}"
            logging_status = logger_output_marking(
                input_data, job_status, job_message, output_data, each_data.get("OrgID1", "")
            )
            logger.info(f"logging_output_status: {logging_status}")

        except Exception as e:
            logger.error(f"failed due to error in for loop in orches {e}")

    util_sel.driver.quit()

    logger.info("Job orchestration completed...")
    logger.info("Creating Output Files...")

    sys.exit()


if __name__ == "__main__":
    from src.utils.selenium_utils import util_sel
    logger.info("Business Identity Job started")
    if len(sys.argv) < 2:
        logger.info("Crawl Job Ended, due to system argument not passed")
        sys.exit()
    else:
        try:
            country_name = str(sys.argv[1]).lower().strip()
            logger.info(f"The `country_name` passed is: {country_name}")
            if country_name not in conf.CONFIGURED_COUNTRIES:
                logger.info(f"Crawl Job Ended, due to the given country is not configured: {country_name}")
                sys.exit()
            overall_status = main()
            logger.info(f"Overall Job Status -> {overall_status}")
        except ValueError:
            logger.info(f"Crawl Job Ended, due to system argument is not an string: {sys.argv[1]}")
            sys.exit()