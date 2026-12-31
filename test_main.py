from main import check

assert check("আমার ৫০০ টাকা দরকার", "I need 500 taka") == []
assert check("Cuesta 1.000,50 euros", "It costs 1,000.50 euros") == []
assert check("Tengo 3 gatos", "I have three cats") == []
assert check("আমার ৫০০ টাকা দরকার", "I need 50 taka")
assert check("你好，你今天好吗？", "你好，你今天好吗？")
assert check("Escribe a ana@example.com.", "Write to Ana.")
assert check("Escribe a ana@example.com.", "Write to ana@example.com.") == []
assert check("访问https://example.com/a，谢谢", "Visit https://example.com/a, thanks") == []
assert check("Hola", "")
assert check("Hola", "Hello! " * 50)
print("ok")
