import re

file_path = r'd:\rustdesk_work\rustdesk\flutter\lib\generated_bridge.dart'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

in_lookup = False
in_asFunction = False

for i in range(len(lines)):
    line = lines[i]
    
    if 'MacSetPrivacyMode' in line:
        continue
        
    if '_lookup<ffi.NativeFunction<' in line:
        in_lookup = True
        
    if '.asFunction<' in line:
        in_lookup = False
        in_asFunction = True
        
    if ')>();' in line or ')>>(' in line or ')>(' in line or ') { ' in line or ') {' in line or ')>();' in line:
        pass # We might be ending a block soon, but let's just do inline replacements carefully.

    # If it's a wire_ function declaration
    if line.strip().startswith('void wire_') or line.strip().startswith('WireSyncReturn wire_') or line.strip().startswith('int wire_'):
        in_asFunction = True # it's the start of the Dart wrapper

    if 'ffi.Pointer<ffi.Bool>' in line:
        if in_lookup:
            lines[i] = line.replace('ffi.Pointer<ffi.Bool>', 'ffi.Bool')
        elif in_asFunction or 'wire_' in line or 'void Function' in line:
            lines[i] = line.replace('ffi.Pointer<ffi.Bool>', 'bool')
        else:
            # For parameters in the Dart wrapper, like `ffi.Pointer<ffi.Bool> include_hidden,`
            lines[i] = line.replace('ffi.Pointer<ffi.Bool>', 'bool')

    if ');' in line or ') {' in line or ')>>(' in line:
        if not ('Function(' in line and not line.strip().endswith(';')):
            # reset states at end of statement/declaration
            if ')' in line: 
                pass

# Let's just do a simpler approach:
# 1. In lines containing `ffi.Pointer<ffi.Bool>,`, if the previous context was `NativeFunction`, replace with `ffi.Bool,`.
# If previous context was `asFunction`, replace with `bool,`.
# If the line has `ffi.Pointer<ffi.Bool> param_name`, replace with `bool param_name`.

for i in range(len(lines)):
    line = lines[i]
    if 'MacSetPrivacyMode' in line:
        continue
        
    # Parameter declarations: ffi.Pointer<ffi.Bool> param_name,
    line = re.sub(r'ffi\.Pointer<ffi\.Bool>\s+([a-zA-Z0-9_]+)', r'bool \1', line)
    
    # Types in NativeFunction vs asFunction can be tricky.
    # Let's look up to 15 lines above to see if we are in NativeFunction or asFunction
    if 'ffi.Pointer<ffi.Bool>' in line:
        is_native = False
        is_asfunc = False
        for j in range(i, max(-1, i-20), -1):
            if 'NativeFunction' in lines[j]:
                is_native = True
                break
            if 'asFunction' in lines[j]:
                is_asfunc = True
                break
        
        if is_native:
            line = line.replace('ffi.Pointer<ffi.Bool>', 'ffi.Bool')
        else:
            line = line.replace('ffi.Pointer<ffi.Bool>', 'bool')
            
    lines[i] = line

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)
