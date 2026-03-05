import sys
import os

# Netlify creates python-dependencies directory during build
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../.netlify/python-dependencies')))

from mangum import Mangum
from api.index import app

handler = Mangum(app, lifespan="off")
