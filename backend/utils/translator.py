from deep_translator import GoogleTranslator

def translate_text(text, target_lang):
    if target_lang == 'English' or not text:
        return text
        
    lang_map = {
        'Hindi': 'hi',
        'Marathi': 'mr'
    }
    
    target = lang_map.get(target_lang)
    if not target:
        return text
        
    try:
        # We translate line by line to maintain structure better
        lines = text.split('\n')
        translated_lines = []
        
        translator = GoogleTranslator(source='auto', target=target)
        
        for line in lines:
            if ':' in line:
                key, val = line.split(':', 1)
                # Translate both but keep colon
                trans_key = translator.translate(key.strip())
                trans_val = translator.translate(val.strip())
                translated_lines.append(f"{trans_key}: {trans_val}")
            else:
                translated_lines.append(translator.translate(line))
                
        return '\n'.join(translated_lines)
    except Exception as e:
        print(f"Translation Error: {e}")
        return text
