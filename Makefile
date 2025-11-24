.PHONY: crypto
crypto: 
	poetry run python -m crypto

.PHONY: crypto-analysis
crypto-analysis:  
	poetry run python -m crypto_analysis


.PHONY: rsi-compiler
rsi-compiler:  
	poetry run python -m rsiCompiler


.PHONY: test
test:  
	poetry run python -m test.test_cbot