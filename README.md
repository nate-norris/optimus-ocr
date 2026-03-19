# Optimus --- Trainable OCR Data Extraction System

## Overview

**Optimus** is a document processing and data-extraction application designed to convert unstructured technical documents into structured, reusable datasets.

The system was developed to process documents that do not contain machine-readable text --- such as scanned PDFs or images --- and transform them into structured data through a combination of OCR, image preprocessing, and user-defined extraction rules.

Rather than functioning as a simple OCR utility, Optimus enables users to **define data extraction logic once and reuse it across recurring document formats**, allowing repeatable automation of complex document analysis workflows.

The project was originally created to support analysis of **Lot Acceptance Test Reports (LATRs)** used to establish baseline reliability metrics for ammunition lots entering Marine Corps inventory.

------------------------------------------------------------------------

## Problem Statement

Many technical and operational documents exist only as scanned images or poorly structured PDFs. While OCR can recover text, extracting meaningful data from these documents typically requires manual review and transcription.

Common challenges include:

-   Documents lacking embedded text layers
-   Inconsistent layouts across reports
-   Data scattered across tables, paragraphs, and sections
-   Repetitive manual extraction workflows
-   Need for structured export into analytical tools

Optimus addresses these challenges by combining OCR with a trainable extraction system.

------------------------------------------------------------------------

## Core Features

### Document Normalization

Optimus accepts multiple file formats including images and PDFs. Documents without accessible text are converted into a standardized high-quality image format suitable for OCR processing.

-   PDF handling via Ghostscript
-   Conversion to TIFF for optimal OCR accuracy
-   Multi-page document support

------------------------------------------------------------------------

### Image Preprocessing

Users can improve OCR accuracy through configurable image manipulation
powered by ImageMagick:

-   Background lightening
-   Noise reduction
-   Contrast enhancement
-   Text boldening
-   General cleanup operations

This human-guided preprocessing step allows difficult documents to be optimized before recognition.

------------------------------------------------------------------------

### Optical Character Recognition

Text extraction is performed using Tesseract OCR after preprocessing.

OCR output becomes the searchable foundation for downstream data extraction rather than the final product.

------------------------------------------------------------------------

### Interactive Data Extraction

Users iteratively select regions within a document to define
**extractions**, such as:

-   tables
-   paragraphs
-   blocks
-   individual data fields

Extracted values are collected into a structured table interface during processing.

------------------------------------------------------------------------

### Assisted Pattern Matching

Optimus provides helper tools that simplify data matching without requiring users to write complex regular expressions.

Supported matching concepts include:

-   numeric ranges
-   floating-point values
-   date structures
-   pattern-based data discovery

Regex is used internally but abstracted behind user-friendly controls.

------------------------------------------------------------------------

### Trainable Extraction Templates

A defining feature of Optimus is its ability to remember how data was
extracted.

The system records:

-   approximate document location
-   structural context
-   extraction logic
-   optional data typing

Saved extraction definitions can be reused on future documents with similar structure, enabling repeatable automated workflows.

This approach allows users to define extraction rules once and apply them across entire document sets.

------------------------------------------------------------------------

### Structured Export

After extraction, collected data can be exported for analysis.

-   Excel export supported
-   Structured tabular output
-   Suitable for reliability analysis and reporting workflows

------------------------------------------------------------------------

## Primary Use Case

Optimus was developed to analyze **Lot Acceptance Test Reports (LATRs)** for ammunition acceptance containing dispersed technical data across multiple sections and tables.

The application enabled analysts to:

1.  Define required data points once.
2.  Apply extraction rules to recurring report formats.
3.  Rapidly convert large volumes of reports into structured datasets.

------------------------------------------------------------------------

## Design Philosophy

Optimus follows several guiding principles:

-   OCR is a tool, not the goal.
-   Human-guided preprocessing improves automation reliability.
-   Repetition should be automated after initial definition.
-   Structured data extraction should not require programming expertise.
-   Deterministic workflows are preferred over opaque automation.

------------------------------------------------------------------------

## Technology Stack

-   Tesseract OCR --- text recognition
-   ImageMagick --- image preprocessing
-   Ghostscript --- PDF rasterization
-   Tkinter --- Desktop application workflow

------------------------------------------------------------------------

## Project Status

This project represents a completed experimental system demonstrating
repeatable document extraction workflows built on deterministic OCR
techniques.

It is preserved as a reference implementation of a trainable document
extraction pipeline.