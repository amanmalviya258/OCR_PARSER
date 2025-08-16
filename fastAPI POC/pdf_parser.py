import openai
import json

# Hardcoded OpenAI API key
OPENAI_API_KEY = ""

from openai import AsyncOpenAI

# Helper function to call OpenAI API (compatible with openai>=1.0.0)
async def extract_fields_with_openai(extracted_text: str) -> dict:
    prompt = (
        "You are an expert insurance document parser. Extract the following fields from the provided insurance document text. "
        "Be robust to formatting, tables, and variations in field names. "
        "If a field is not present, return 'N/A' for that field. "
        "Return only a valid JSON object with these fields and no other text. "
        "Do not hallucinate values. If a value is present in a table, extract it. "
        "If a value is a currency, preserve the currency symbol and formatting. "
        "If a value is a date, preserve the format as in the document. "
        "For phone numbers, extract the full number if present, even if formatted with spaces or dashes. "
        "For codes, extract the exact code string if present, otherwise return 'N/A'. "
        "For premium values, extract the full value including currency and decimals, even if in a table. "
        "For 'Base_premium', follow these rules carefully: First, look for 'base premium' or 'base price' in the document and use that value. If not found, use 'Modal Premium Paid'. If none of these are present, use 'Net Premium' as the base price if available. If none of these are present, make your best guess for the base price, which should generally exclude any addons, CGST, IGST, and other taxes. Do not sum or combine with other premium values. Ignore 'Premium on Add-on Cover', 'Premium on Health Prime Rider', etc. Only use the value for 'Base Premium' or the fallback as described. "
        "For 'Own_damage_premium', look for similar terms or table entries. "
        "If the document text is missing initial letters of words, infer and reconstruct the correct word where possible. "
        "For 'Insurance_policy_type', extract the exact type from the document context (e.g., 'Individual', 'Family Floater', 'Group', etc.) and do not assume 'Family Floater' unless the text clearly indicates it. If it is a health insurance, include 'Health Insurance: <type>' as the value. "
        "Here are the fields to extract (keys must match exactly):\n"
        "{\n"
        "  'Insurance_company_name': '',\n"
        "  'Insurance_plan_name': '',\n"
        "  'Insurance_policy_type': '',\n"
        "  'Insurance_policy_number': '',\n"
        "  'Vehicle_registration_number': '',\n"
        "  'Engine_number': '',\n"
        "  'Chassis_number': '',\n"
        "  'Policyholder_name': '',\n"
        "  'Policyholder_address': '',\n"
        "  'Policyholder_phone_number': '',\n"
        "  'Policyholder_emailid': '',\n"
        "  'Intermediary_code': '',\n"
        "  'Intermediary_name': '',\n"
        "  'Intermediary_phone_number': '',\n"
        "  'Intermediary_emailid': '',\n"
        "  'Total_premium_paid': '',\n"
        "  'Own_damage_premium': '',\n"
        "  'Base_premium': '',\n"
        "  'Policy_start_date': '',\n"
        "  'Policy_expiry_date': '',\n"
        "  'Policy_issuance_date': ''\n"
        "}\n\n"
        "Document text:\n" + extracted_text
    )
    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    response = await client.chat.completions.create(
        #model="gpt-4.1-2025-04-14", // worked
       # model="gpt-3.5-turbo",  // not worked
       model="gpt-4.1-mini-2025-04-14", # worked
     # model="gpt-4.1-nano",// not worked
    # model="gpt-4o-mini", //not worked
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        max_completion_tokens=10000
    )
    content = response.choices[0].message.content.strip()
    
    # Extract token usage information
    token_usage = {
        "prompt_tokens": response.usage.prompt_tokens,
        "completion_tokens": response.usage.completion_tokens,
        "total_tokens": response.usage.total_tokens
    }
    
    try:
        parsed_json = json.loads(content)
        return {"fields": parsed_json, "token_usage": token_usage}
    except Exception:
        return {"error": "OpenAI did not return valid JSON", "raw": content, "token_usage": token_usage}
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
import pymupdf
from pathlib import Path
from fastapi import Body
from fastapi import Request
import time
from collections import defaultdict

# Create router for PDF parsing endpoints
router = APIRouter(prefix="/pdf", tags=["PDF Parser"])

# Create temp directory for file processing
TEMP_DIR = Path("./temp")
TEMP_DIR.mkdir(exist_ok=True)

# Rate limiting
RATE_LIMIT = 10
RATE_LIMIT_WINDOW = 150  # seconds
rate_limit_store = defaultdict(list)

async def read_pdf_pymupdf(file_path: str, save_txt: bool = True) -> dict:
    """
    Parse PDF using PyMuPDF and return extracted text
    Optionally save extracted text to a .txt file
    """
    try:
        doc = pymupdf.open(file_path)
        if not doc:
            return {"success": False, "error": "Failed to open PDF with PyMuPDF"}

        extracted_text = []
        all_text = ""  # For saving to txt file
        tables = []

        for page_num, page in enumerate(doc, 1):
            # Try to get text using both default and blocks
            text = page.get_text()
            block_text = page.get_text("blocks")
            # Combine block text if it has more content
            if block_text and len(block_text) > len(text):
                text = "\n".join([str(b[4]).strip() for b in block_text if str(b[4]).strip()])
            if text.strip():
                extracted_text.append({
                    "page": page_num,
                    "text": text.strip()
                })
                all_text += f"--- Page {page_num} ---\n{text.strip()}\n\n"

            # Extract table-like data using get_text('dict')
            page_dict = page.get_text("dict")
            # Attempt to extract tables: group lines by y coordinate, then group spans by x coordinate
            lines = page_dict.get("blocks", [])
            page_tables = []
            for block in lines:
                if block["type"] == 0:  # text block
                    block_lines = block.get("lines", [])
                    for line in block_lines:
                        row = [span["text"].strip() for span in line.get("spans", []) if span["text"].strip()]
                        if row:
                            page_tables.append(row)
            if page_tables:
                tables.append({"page": page_num, "rows": page_tables})

        doc.close()

        # Normalize whitespace and remove artifacts
        all_text = '\n'.join([line.strip() for line in all_text.splitlines() if line.strip()])

        # Do not save to txt file anymore
        return {
            "success": True,
            "total_pages": len(extracted_text),
            "extracted_text": extracted_text,
            "raw_text": all_text,
            "tables": tables
        }
    except Exception as e:
        return {"success": False, "error": f"PyMuPDF parsing failed: {str(e)}"}
import re

#route: accept an uploaded PDF file instead of file path
@router.post("/parse-pdf")
async def parse_pdf_from_upload(
    request: Request,
    files: list[UploadFile] = File(...),
    save_txt: bool = Body(True, embed=True)
):
    # Rate limiting
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    # Remove old timestamps
    rate_limit_store[ip] = [t for t in rate_limit_store[ip] if now - t < RATE_LIMIT_WINDOW]
    if len(rate_limit_store[ip]) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Rate limit exceeded. Please try again later.")
    rate_limit_store[ip].append(now)

    if len(files) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 PDF files allowed per request.")


    results = []
    total_token_usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    
    for file in files:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            results.append({"filename": file.filename, "error": "Only PDF files are allowed"})
            continue
        temp_file_path = TEMP_DIR / f"temp_{file.filename}"
        try:
            with open(temp_file_path, "wb") as temp_file:
                content = await file.read()
                temp_file.write(content)
            result = await read_pdf_pymupdf(str(temp_file_path), save_txt)
            if not result.get("success"):
                if temp_file_path.exists():
                    temp_file_path.unlink()
                results.append({"filename": file.filename, "error": f"pymupdf parsing failed: {result.get('error', 'Unknown error')}"})
                continue
            is_ocr_pdf = False
            first_page_text = result["extracted_text"][0]["text"] if result["extracted_text"] else ""
            if len(first_page_text.strip()) < 20:
                is_ocr_pdf = True
            ocr_txt_path = None
            if is_ocr_pdf:
                import fitz
                import pytesseract
                from PIL import Image
                import io
                import os
                pytesseract.pytesseract.tesseract_cmd = r"C:\Users\amanm\scoop\apps\tesseract\current\tesseract.exe"
                os.environ["TESSDATA_PREFIX"] = r"C:\Users\amanm\scoop\apps\tesseract-languages\current"
                pdf_path = str(temp_file_path)
                ocr_txt_path = TEMP_DIR / f"{Path(file.filename).stem}_ocr.txt"
                doc = fitz.open(pdf_path)
                with open(ocr_txt_path, "wb") as out:
                    for page_number in range(len(doc)):
                        page = doc.load_page(page_number)
                        pix = page.get_pixmap(dpi=300)
                        img_bytes = pix.tobytes("png")
                        image = Image.open(io.BytesIO(img_bytes))
                        text = pytesseract.image_to_string(image)
                        out.write(text.encode("utf-8"))
                        out.write(b'\f')
                doc.close()
            if temp_file_path.exists():
                temp_file_path.unlink()
            if is_ocr_pdf:
                if not ocr_txt_path or not Path(ocr_txt_path).exists() or Path(ocr_txt_path).stat().st_size == 0:
                    results.append({"filename": file.filename, "error": "OCR parsing not done: txt file creation error or file is empty"})
                    continue
                with open(ocr_txt_path, "r", encoding="utf-8") as f:
                    extracted_text = f.read()
                try:
                    openai_response = await extract_fields_with_openai(extracted_text)
                    if "error" in openai_response:
                        results.append({"filename": file.filename, "error": f"OpenAI error: {openai_response.get('error', 'Unknown error')}", "token_usage": openai_response.get("token_usage", {})})
                        if "token_usage" in openai_response:
                            for key in total_token_usage:
                                total_token_usage[key] += openai_response["token_usage"].get(key, 0)
                        continue
                    
                    fields = openai_response["fields"]
                    token_usage = openai_response["token_usage"]
                    
                    # Aggregate token usage
                    for key in total_token_usage:
                        total_token_usage[key] += token_usage.get(key, 0)
                        
                except Exception as openai_error:
                    results.append({"filename": file.filename, "error": f"OpenAI error: {str(openai_error)}"})
                    continue
                # Delete OCR txt file after use
                if ocr_txt_path and Path(ocr_txt_path).exists():
                    Path(ocr_txt_path).unlink()
                base_premium = fields.get("Base_premium")
                if base_premium:
                    import re
                    match = re.search(r"(Rs\.?\s*\d+[,.]?\d*)", base_premium)
                    if match:
                        fields["Base_premium"] = match.group(1)
                    else:
                        match = re.search(r"(\d+[,.]?\d*)", base_premium)
                        if match:
                            fields["Base_premium"] = match.group(1)
                        else:
                            fields["Base_premium"] = "N/A"
                results.append({"filename": file.filename, "fields": fields, "token_usage": token_usage})
            else:
                extracted_text = result.get("raw_text", "")
                try:
                    openai_response = await extract_fields_with_openai(extracted_text)
                    if "error" in openai_response:
                        results.append({"filename": file.filename, "error": f"OpenAI error: {openai_response.get('error', 'Unknown error')}", "token_usage": openai_response.get("token_usage", {})})
                        if "token_usage" in openai_response:
                            for key in total_token_usage:
                                total_token_usage[key] += openai_response["token_usage"].get(key, 0)
                        continue
                    
                    fields = openai_response["fields"]
                    token_usage = openai_response["token_usage"]
                    
                    # Aggregate token usage
                    for key in total_token_usage:
                        total_token_usage[key] += token_usage.get(key, 0)
                        
                except Exception as openai_error:
                    results.append({"filename": file.filename, "error": f"OpenAI error: {str(openai_error)}"})
                    continue
                results.append({"filename": file.filename, "fields": fields, "token_usage": token_usage})
        except Exception as e:
            if temp_file_path.exists():
                temp_file_path.unlink()
            results.append({"filename": file.filename, "error": f"Unexpected error: {str(e)}"})
    
    return JSONResponse(status_code=200, content={
        "success": True, 
        "message": "PDF processing completed", 
        "total_token_usage": total_token_usage,
        "results": results
    })
