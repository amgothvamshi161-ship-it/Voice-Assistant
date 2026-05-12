from core.nlp_engine import analyze_intent
import sys

print("Testing nlp_engine...")
try:
    print(analyze_intent("hello Nova"))
except Exception as e:
    print(f"Test Script Caught Error: {e}")
