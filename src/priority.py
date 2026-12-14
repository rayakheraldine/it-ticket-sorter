def apply_modifiers(base: str, vip: bool, has_deadline: bool) -> str:
    level = int(base[1])          
    if vip:
        level -= 1                
    if has_deadline:
        level -= 1
    level = max(level, 1)         
    return f"P{level}"       
