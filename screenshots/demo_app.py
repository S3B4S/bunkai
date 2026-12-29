"""Changes the copy of the source in `<work>/src` so that it can be driven by make.sh:
python3 demo_app.py <work>"""
import sys

work = sys.argv[1]
KEYS = dict(a=0, s=1, d=2, f=3, h=4, g=5, x=7, c=8, v=9, w=13, r=15, y=16, t=17, o=31, p=35, l=37, j=38, k=40, n=45)
KEYS.update({']': 30, '[': 33, '/': 44, 'enter': 36, 'esc': 53})


def change(path, *edits):
    path = f'{work}/src/{path}'
    text = open(path).read()
    for old, new in edits:
        if text.count(old) != 1:
            sys.exit(f'demo_app.py: the source changed, {path} should have this once:\n{old}')
        text = text.replace(old, new)
    open(path, 'w').write(text)


POLL = '''// Tells make.sh which window to capture, and presses the key it wrote to `keys`.
static void demo_poll(void) {
    NSString *home = @(getenv("HOME")), *file = [home stringByAppendingPathComponent:@"keys"];
    NSWindow *w = nil;
    for (NSWindow *x in NSApp.windows) if (x.visible && x.canBecomeKeyWindow) w = x;
    if (!w) return;
    [[NSString stringWithFormat:@"%ld", (long)w.windowNumber] writeToFile:[home stringByAppendingPathComponent:@"window"] atomically:YES encoding:NSUTF8StringEncoding error:nil];
    NSString *k = [[NSString stringWithContentsOfFile:file encoding:NSUTF8StringEncoding error:nil] stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
    if (!k.length) return;
    [NSFileManager.defaultManager removeItemAtPath:file error:nil];
    if ([k isEqual:@"front"]) { [NSApp activateIgnoringOtherApps:YES]; [w makeKeyAndOrderFront:nil]; return; }
    NSNumber *code = @{CODES}[k.lowercaseString];
    NSString *c = [k isEqual:@"enter"] ? @"\\r" : [k isEqual:@"esc"] ? @"\\033" : k;
    NSEventModifierFlags held = [k.lowercaseString isEqual:k] ? 0 : NSEventModifierFlagShift;
    for (int up = 0; up < 2; up++)
        [NSApp postEvent:[NSEvent keyEventWithType:up ? NSEventTypeKeyUp : NSEventTypeKeyDown location:NSZeroPoint modifierFlags:held
            timestamp:NSProcessInfo.processInfo.systemUptime windowNumber:w.windowNumber context:nil characters:c
            charactersIgnoringModifiers:c isARepeat:NO keyCode:code.unsignedShortValue] atStart:NO];
}

'''.replace('CODES', ', '.join(f'@"{k}": @{v}' for k, v in KEYS.items()))

START = '// Call once, after the window opened'
HOTKEY = 'if (RegisterEventHotKey(kVK_ANSI_B, controlKey | optionKey, hk, GetApplicationEventTarget(), 0, &ref) != noErr)'
change('app/tray.m',
       # The stand-in for `gh` goes before the real one, so nothing reaches GitHub.
       ('@"/opt/homebrew/bin:', f'@"{work}/bin:/opt/homebrew/bin:'),
       # The hotkey stays with the installed app.
       (HOTKEY, '(void)hk; (void)ref; if (0)'),
       (START, POLL + START),
       ('    EventTypeSpec spec =', '    [NSTimer scheduledTimerWithTimeInterval:0.1 repeats:YES block:^(NSTimer *t) { (void)t; demo_poll(); }];\n    EventTypeSpec spec ='))
# The sample home folder is not in /Users, but should look like any other.
change('app/view.blood', ('    let p = path.split("/")\n    if p.len() < 4',
                          '    let q = path.split("/home/code/")\n    if q.len() == 2 { return "~/code/${q[1]}" }\n    let p = path.split("/")\n    if p.len() < 4'))
change('make-app.sh', ('local.bunkai<', 'local.bunkai.demo<'))
