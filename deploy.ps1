# Deployment script for AI Chief of Staff (Google Cloud Run)

$PROJECT_ID = gcloud config get-value project
$REGION = "us-central1"
$BACKEND_SERVICE = "chief-of-staff-api"
$FRONTEND_SERVICE = "chief-of-staff-web"

if (-not $PROJECT_ID) {
    Write-Error "No Google Cloud Project ID found. Please run 'gcloud config set project [YOUR_PROJECT_ID]'"
    exit
}

Write-Host "🚀 Starting deployment for Project: $PROJECT_ID in Region: $REGION..." -ForegroundColor Cyan

# Build and Deploy Backend
Write-Host "📦 Deploying Backend Service: $BACKEND_SERVICE..." -ForegroundColor Yellow
cd backend

$GEMINI_KEY = ""
foreach($line in Get-Content .env) {
    if($line -match "^GEMINI_API_KEY=(.*)") {
        $GEMINI_KEY = $matches[1].Trim()
        break
    }
}

if (-not $GEMINI_KEY) {
    Write-Error "GEMINI_API_KEY not found in .env file."
    exit
}

gcloud run deploy $BACKEND_SERVICE `
    --source . `
    --region $REGION `
    --allow-unauthenticated `
    --set-env-vars "GEMINI_API_KEY=$GEMINI_KEY"

# Get backend URL
$BACKEND_URL = gcloud run services describe $BACKEND_SERVICE --region $REGION --format 'value(status.url)'
Write-Host "✅ Backend deployed at: $BACKEND_URL" -ForegroundColor Green

# 2. Build and Deploy Frontend
Write-Host "📦 Deploying Frontend Service: $FRONTEND_SERVICE..." -ForegroundColor Yellow
cd ../frontend
gcloud run deploy $FRONTEND_SERVICE `
    --source . `
    --region $REGION `
    --allow-unauthenticated `
    --set-env-vars "BACKEND_URL=$BACKEND_URL"

$FRONTEND_URL = gcloud run services describe $FRONTEND_SERVICE --region $REGION --format 'value(status.url)'
Write-Host "🚀 SUCCESS! AI Chief of Staff is live at: $FRONTEND_URL" -ForegroundColor Green

cd ..
