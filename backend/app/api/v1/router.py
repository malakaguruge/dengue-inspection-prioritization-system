from fastapi import APIRouter

from app.api.v1 import auth


api_router = APIRouter()

# Authentication endpoints
api_router.include_router(auth.router)

#This file acts as the central router for all API endpoints in version 1 of the API. 
# It imports and includes the authentication router, 
# which contains the login and current-user endpoints. 
# Additional routers for other resources can be added here as needed.