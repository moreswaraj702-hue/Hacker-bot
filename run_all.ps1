Write-Host "Phase 1: Embedding (GPU)"
taskkill /IM ollama.exe /F
python -m app.pipelines.run_pipeline

Write-Host "Phase 2: Assign GPU to Qwen"
Start-Process ollama serve

Start-Sleep -Seconds 5

Write-Host "Phase 3: Evaluation (Qwen uses GPU)"
python app/evaluation/run_eval.py
python app/evaluation/summarize.py