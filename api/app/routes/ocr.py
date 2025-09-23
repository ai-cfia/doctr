# Copyright (C) 2021-2025, Mindee.

# This program is licensed under the Apache License 2.0.
# See LICENSE or go to <https://opensource.org/licenses/Apache-2.0> for full license details.

import time

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.schemas import OCRBlock, OCRIn, OCRLine, OCROut, OCRPage, OCRWord
from app.utils import get_documents, resolve_geometry
from app.vision import init_predictor

router = APIRouter()


@router.post("/", response_model=list[OCROut], status_code=status.HTTP_200_OK, summary="Perform OCR")
async def perform_ocr(request: OCRIn = Depends(), files: list[UploadFile] = [File(...)]):
    """Runs docTR OCR model to analyze the input image"""
    try:
        print("DEBUG: Starting get_documents...")
        doc_start_time = time.time()
        # generator object to list
        content, filenames = await get_documents(files)
        doc_end_time = time.time()
        print(f"DEBUG: get_documents complete in {doc_end_time - doc_start_time:.2f} seconds")

        print("DEBUG: Starting init_predictor...")
        pred_init_start_time = time.time()
        predictor = init_predictor(request)
        pred_init_end_time = time.time()
        print(f"DEBUG: init_predictor complete in {pred_init_end_time - pred_init_start_time:.2f} seconds")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    print(f"DEBUG: Initial content length: {len(content)}")
    # print(f"DEBUG: Initial filenames: {filenames}")
    # print(f"DEBUG: pg_start: {request.pg_start}, pg_end: {request.pg_end}")

    # Apply page range filtering before sending to predictor (assuming single file)
    if request.pg_start is not None or request.pg_end is not None:
        start_idx = (request.pg_start - 1) if request.pg_start is not None else 0
        end_idx = request.pg_end if request.pg_end is not None else len(content)

        # print(f"DEBUG: Calculated start_idx: {start_idx}, end_idx: {end_idx}")

        # Validate page range
        if start_idx < 0:
            raise HTTPException(status_code=400, detail="pg_start must be >= 1")
        if end_idx > len(content):
            raise HTTPException(status_code=400, detail=f"pg_end must be <= {len(content)} (total pages)")
        if request.pg_start is not None and request.pg_end is not None and start_idx >= end_idx:
            raise HTTPException(status_code=400, detail="pg_start must be <= pg_end")

        # print(f"DEBUG: Before filtering - content length: {len(content)}")
        content = content[start_idx:end_idx]
        # print(f"DEBUG: After filtering - content length: {len(content)}")

        # For single file, use the same filename for all pages in the range
        filename = filenames[0] if filenames else ""
        filenames = [filename] * len(content)
        # print(f"DEBUG: Updated filenames: {filenames}")

    print("DEBUG: Starting predictor processing...")
    # print(f"DEBUG: Content type: {type(content)}")
    # print(f"DEBUG: Content shape info: {[c.shape if hasattr(c, 'shape') else type(c) for c in content]}")

    start_time = time.time()
    out = predictor(content)
    end_time = time.time()

    print(f"DEBUG: Predictor processing complete in {end_time - start_time:.2f} seconds")
    # print(f"DEBUG: Output pages: {len(out.pages)}")
    # print(f"DEBUG: Output type: {type(out)}")

    print("DEBUG: Starting result formatting...")
    format_start_time = time.time()

    results = [
        OCROut(
            name=filenames[i],
            orientation=page.orientation,
            language=page.language,
            dimensions=page.dimensions,
            items=[
                OCRPage(
                    blocks=[
                        OCRBlock(
                            geometry=resolve_geometry(block.geometry),
                            objectness_score=round(block.objectness_score, 2),
                            lines=[
                                OCRLine(
                                    geometry=resolve_geometry(line.geometry),
                                    objectness_score=round(line.objectness_score, 2),
                                    words=[
                                        OCRWord(
                                            value=word.value,
                                            geometry=resolve_geometry(word.geometry),
                                            objectness_score=round(word.objectness_score, 2),
                                            confidence=round(word.confidence, 2),
                                            crop_orientation=word.crop_orientation,
                                        )
                                        for word in line.words
                                    ],
                                )
                                for line in block.lines
                            ],
                        )
                        for block in page.blocks
                    ]
                )
            ],
        )
        for i, page in enumerate(out.pages)
    ]

    format_end_time = time.time()
    print(f"DEBUG: Result formatting complete in {format_end_time - format_start_time:.2f} seconds")
    print(f"DEBUG: Total results: {len(results)}")

    return results
