import tiktoken

enc = tiktoken.encoding_for_model("gpt-4o")

text = "Hello, world! This is a test string to demonstrate tokenization."
tokens = enc.encode(text)

print("Tokens", tokens)

dec = enc.decode(tokens)
print("Decoded:", dec)