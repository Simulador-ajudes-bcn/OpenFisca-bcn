clean:
	rm -rf build dist *.egg-info
	find . -name '*.pyc' -exec rm \{\} \;

dist:
	flake8

test:
	PYTHONPATH="`pwd`:$PYTHONPATH" openfisca test --country-package openfisca_barcelona openfisca_barcelona/tests

test_remote_debug:
	openfisca-debug-test --debugserver ${DEBUG_SERVER} --country-package openfisca_barcelona openfisca_barcelona/tests

test_verbose:
	openfisca test -v --country-package openfisca_barcelona openfisca_barcelona/tests

run:
	PYTHONPATH="`pwd`:$PYTHONPATH" openfisca serve --country-package openfisca_barcelona --port 2000

prod-run:
	openfisca serve  --configuration-file src/production-config/config.py --port ${PORT}

download-wheels:
	mkdir -p ./wheels
	pip wheel -r requirements/dev.txt -w wheels

build:
	python setup.py bdist_wheel
	cp dist/* wheels/

deploy-heroku:
	git push heroku master
