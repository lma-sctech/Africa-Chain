$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$stage=New-Item -ItemType Directory -Path ("runner/build-"+[guid]::NewGuid().ToString('N')+".local")
Copy-Item runner/url_review.py,runner/html_review.py,runner/reader.py,runner/feed_transport.py,runner/agent_v2.py,runner/catalogue.py,runner/metrics.py,runner/private_link.py,backend/hub/extraction.py,backend/hub/feeds.py -Destination $stage.FullName
Copy-Item runner/Dockerfile.v2 -Destination (Join-Path $stage.FullName Dockerfile)
docker build --platform linux/amd64 -t sc-hub-runner:catalogue-v2 $stage.FullName
if($LASTEXITCODE){ throw 'Image build failed' }
docker run --rm --network none --read-only --cap-drop ALL --tmpfs /tmp -v "${PWD}/tests/runner_v2.py:/app/runner_v2.py:ro" sc-hub-runner:catalogue-v2 python runner_v2.py
if($LASTEXITCODE){ throw 'Isolated tests failed' }
docker run --rm --network none --read-only --cap-drop ALL --tmpfs /tmp -v "${PWD}/tests/html_runner.py:/app/html_runner.py:ro" sc-hub-runner:catalogue-v2 python html_runner.py
if($LASTEXITCODE){ throw 'HTML tests failed' }
docker run --rm --network none --read-only --cap-drop ALL --tmpfs /tmp -v "${PWD}/tests/review_gate.py:/app/review_gate.py:ro" sc-hub-runner:catalogue-v2 python review_gate.py
if($LASTEXITCODE){ throw 'URL review tests failed' }
& (Join-Path $PSScriptRoot 'clear-stage.ps1') -Path $stage.FullName
