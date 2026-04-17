# -*- coding: utf-8 -*-
"""应用入口"""
import os
from app import create_app
from app.services.model_service import ModelService

app = create_app()

with app.app_context():
    os.makedirs(app.config.get('UPLOAD_FOLDER', '/app/uploads'), exist_ok=True)
    os.makedirs(app.config.get('RESULT_FOLDER', '/app/results'), exist_ok=True)
    os.makedirs(app.config.get('MODEL_FOLDER', '/app/models'), exist_ok=True)
    ModelService.init_default_model()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('FLASK_PORT', '8080')), debug=True)
