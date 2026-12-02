# SummarAI – LLM-Based Text Summarization

## Overview

SummarAI is an AI-powered multi-mode text summarization application that leverages Large Language Models (LLMs) to generate concise and meaningful summaries from different types of content.

The application uses Qwen2.5-7B-Instruct for text summarization, FastAPI for backend communication, and Google Colab for model inference. Cloudflare Tunnel enables communication between the local application and the remotely hosted language model.

## Features

- General Text Summarization
- News Article Summarization
- PDF Document Summarization
- YouTube Video Summarization
- Research Paper Summarization
- Meeting Transcript Summarization
- Multi-mode summarization interface
- 4-bit quantized language model inference
- REST API-based communication

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI |
| Large Language Model | Qwen2.5-7B-Instruct |
| Model Framework | Hugging Face Transformers |
| Model Optimization | 4-bit Quantization |
| Model Hosting | Google Colab |
| API Server | Uvicorn |
| Connectivity | Cloudflare Tunnel |

## System Architecture

User Interface → Local FastAPI Backend → Cloudflare Tunnel → Google Colab FastAPI Server → Qwen2.5-7B-Instruct

## Project Structure

- `backend/` – Local FastAPI backend
- `frontend/` – Web application interface
- `notebooks/` – Google Colab model implementation
- `requirements.txt` – Local Python dependencies
- `.gitignore` – Git exclusion configuration

## Installation

Install the required local Python dependencies:

`pip install -r requirements.txt`

Open the notebook in Google Colab, enable a GPU runtime and execute the required cells to initialize the language model and API server.

Configure the local backend with the generated Cloudflare Tunnel URL before running the application.

## Project Purpose

This project demonstrates the practical application of Large Language Models, Natural Language Processing, model quantization, REST APIs and remote GPU-based inference in an integrated text summarization system.