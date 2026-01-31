run:
	python advanced_theft_detection.py
	python theft_detection_system.py

build:
	docker build -t myapp .

json-check:
	python validate_json.py config_template.json