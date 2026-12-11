from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from common.auth import get_web_current_user
from common.csrf import csrf_context
from services.products_service import get_products


web_product_router = APIRouter(tags=['Web Products'], include_in_schema=False)
templates = Jinja2Templates(directory='templates', context_processors=[csrf_context])


@web_product_router.get('/products', response_class=HTMLResponse)
def product_list(request: Request):
    current_user = get_web_current_user(request)
    products = get_products()

    return templates.TemplateResponse(request=request, name='products.html',
                                      context={'current_user': current_user, 'products': products})
