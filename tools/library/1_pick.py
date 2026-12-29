import json,csv,re,collections,random
I={};lab={}
for s in('dev','eval'):
    I.update(json.load(open(f'metadata_{s}_clips_info_FSD50K.json')))
    for r in csv.DictReader(open(f'labels_{s}.csv')): lab[r['fname']]=set(r['labels'].split(','))
S=json.load(open('sizes.json'))
NO={'Human_voice','Speech','Vehicle','Engine','Laughter','Gunshot_and_gunfire','Fart','Burping_and_eructation','Toilet_flush','Alarm','Screaming','Crowd','Cough','Sneeze','Domestic_animals_and_pets','Traffic_noise_and_roadway_noise','Power_tool','Speech_synthesizer','Livestock_and_farm_animals_and_working_animals','Respiratory_sounds','Computer_keyboard','Telephone'}
MU={'Music','Musical_instrument'}
# name: (quota, group, regex on title+tags, needed labels, min s, max s, music ok)
C=[('leaves',120,'botanical',r'\b(undergrowth|vegetation|forest floor|compost|flowers?|palm|jungle|leaf|leaves|foliage|rustl\w*|bush(es)?|hedge|shrub|fern|ivy|plants?|autumn)\b',0,.2,14,0),
('grass-hay',60,'botanical',r'\b(grass\w*|hay|reeds?|straw|meadow|weeds?|corn\s?field|wheat)\b',0,.2,14,0),
('twigs-branches',90,'botanical',r'\b(twigs?|branch(es)?|sticks?|snap(ping)? wood|kindling|bamboo|wood (crack|snap|break)\w*|break\w* wood)\b',0,.1,6,0),
('bark-timber',90,'botanical',r'\b(tree|bark|logs?|timber|trunk|wood\w*|balsa|stump|plank)\b',{'Wood','Crack','Knock','Tap','Thump_and_thud','Scratching_(performance_technique)','Squeak','Hammer','Sawing','Crushing'},.1,6,0),
('seeds-pods',60,'botanical',r'\b(seeds?|beans?|nuts?|walnuts?|acorns?|rice|lentils?|pine ?cones?|pods?|gourd|cereal|grain|popcorn|maracas?|shaker)\b',0,.1,6,1),
('fruit-veg',45,'botanical',r'\b(vegetables?|celery|carrots?|apples?|cabbage|lettuce|onions?|peel\w*|fruit|melon|watermelon|orange|potato(es)?|cucumber|pepper|salad|crunch\w*|bite)\b',0,.1,6,0),
('soil-stone',70,'botanical',r'\b(soil|dirt|earth|gravel|sand|mud\w*|dig\w*|shovel|spade|pebbles?|stones?|rocks?|garden\w*)\b',0,.1,8,0),
('footsteps-nature',50,'botanical',r'\b(leaves|grass|forest|gravel|snow|mud|woods|dirt|sand)\b',{'Walk_and_footsteps','Run'},.2,14,0),
('drops',90,'water',r'',{'Drip','Raindrop'},.1,6,0),
('stream',55,'water',r'',{'Stream','Trickle_and_dribble'},2,24,0),
('rain',55,'water',r'',{'Rain'},3,24,0),
('splash-bubble',80,'water',r'\b(bubbl\w*|splash\w*|plop\w*|blub|gurgl\w*|water\w*|underwater)\b',{'Splash_and_splatter','Gurgling','Liquid','Water','Boiling'},.1,6,0),
('wind',60,'air',r'',{'Wind'},2,24,0),
('thunder',25,'air',r'',{'Thunder','Thunderstorm'},1.5,20,0),
('whoosh',110,'motion',r'',{'Whoosh_and_swoosh_and_swish'},.1,4,0),
('birds',120,'life',r'',{'Chirp_and_tweet','Bird_vocalization_and_bird_call_and_bird_song','Crow','Bird'},.2,20,0),
('insects',70,'life',r'',{'Insect','Cricket','Buzz'},.3,20,0),
('frogs',25,'life',r'',{'Frog'},.2,14,0),
('wings-flutter',25,'life',r'\b(wings?|flutter\w*|flap\w*)\b',0,.1,6,0),
('paper-petal',45,'motion',r'',{'Crumpling_and_crinkling','Tearing'},.1,4,0),
('fire',25,'air',r'',{'Crackle','Fire'},.5,14,0),
('impacts',45,'motion',r'',{'Thump_and_thud','Boom','Slam'},.1,4,0),
('taps-clicks',40,'motion',r'',{'Tap','Tick','Finger_snapping','Camera','Ratchet_and_pawl'},.05,1.5,0),
('creak-stretch',30,'motion',r'\b(creak\w*|stretch\w*|squeak\w*|rubber|rope)\b',0,.2,5,0),
('glass-shimmer',20,'motion',r'',{'Chink_and_clink','Glass'},.1,4,0),
('chimes',55,'tone',r'',{'Wind_chime','Chime','Glockenspiel'},.3,10,1),
('kalimba-marimba',55,'tone',r'\b(kalimba|marimba|xylophone|balafon|thumb piano|mbira|wood\s?block)\b',0,.1,6,1),
('harp-pluck',55,'tone',r'',{'Harp','Plucked_string_instrument'},.2,6,1),
('flute-breath',40,'tone',r'\b(flute|ocarina|pan ?pipes?|whistle|recorder|shakuhachi|bamboo)\b',{'Wind_instrument_and_woodwind_instrument','Whistle'},.2,8,1)]
BAD=r'\b(guns?|toilet|hoover|vacuum|vomit\w*|blood\w*|gore|sex\w*|fuck\w*|shit|fart|pee|kill\w*|car|truck|train|bus|traffic|voice|talk\w*|speech|horror|zombie|melee|weapon|sword|explosion|machine|motor|engine|printer|phone|iphone|computer|nikon|camcorder|camera\w*|fuji|shutter|neck\w*|stab|monkeys?|city|sirens?|office|urban|gangsta|alarm|synth\w*|electricity|zipper|unzip|handshake|police|people|voices?|child|mouth|lighter|robot|scream\w*|beep|vent|ventilador|freqroll|record|flapper|plane|air con|street|town|noisy|distortion|explosive|tischbombe|breathump|plastic|tape|velcro|teippi|doors?|doorslam|locker|freezer|gate|toaster|benzin|butane|sint)\b'
X={'insects':r'thunder|frogs?|walking|gas|owls?|burning','leaves':r'case|tin ?foil|almonds|chocolate|toastie|table|glass|jar|packet|eating|bread\w*|metal|keys?|paper|bag|plastic|cloth\w*|money|jacket','grass-hay':r'geese|squeak|bubbl\w*|bubbles|guillotine|raphel|brush|file|reamer|scissors|fire|ice|grasshoppers?|insects?|crickets?|cicadas?|birds?','twigs-branches':r'deadly|zorro|swosh|swoosh|whoosh|air cut\w*|swipe|windy|pot|slow swosh|glass|tape|match(es)?|drum\w*|glow|fish','bark-timber':r'glass|bottle|knife|coins?|bones?|doors?|juic\w*|cabinet|drawer|chair|table|floor|desk|metal','seeds-pods':r'martini|cod|guitar|frogs|boiling|lego|gun|metal|salt','fruit-veg':r'tin ?foil|metal|shatter\w*|cardboard|snap stereo|finger|bucket|bottle|glass|cans?|cancrush\w*|bones?|tape|bag|can','soil-stone':r'metal|birds|bee|stairs|splash|wurf|bath|ice|glass','footsteps-nature':r'concrete|floor','stream':r'birds?|crickets\w*|coffee|pour\w*|filling|cistern\w*|tubes?|closed|sink|taps?|faucet|bath\w*|kitchen|shower|owl|bottle|glass|urin\w*','rain':r'sink|garage|shower|cars?|drum\w*','splash-bubble':r'glass|platsic|metal|shampoo|bip|porcelain|jar|bath\w*|sink|kitchen|kettle|urin\w*|coffee','wind':r'geese|burning|sloshing|footsteps|thunder|bells?|raven|gulls?|church|window|kitchen|room|boots|fire|rain|sea|steps|shipyard\w*|clothes|storm|cars?|fan|blowing (up|nose)','birds':r'chair|dscn|thunder\w*|waves?|frogs|crickets|insect|bee|clap|bells?|steps|track|leaves|cage|chicken|rooster|sea\w*|duck|goose|church|city','fire':r'gas|extinguisher|glass|bag|vinyl|firework\w*|paper','harp-pluck':r'electric|guitar\w*|bass|funky|distort\w*|strum\w*','impacts':r'glass\w*|spoon|arrow|slap|doors?|metal|deep explosion|car|window','glass-shimmer':r'slashkut|slap|smash\w*|break\w*|shatter\w*|crash\w*|plates?|dishes','taps-clicks':r'keyboard|door','paper-petal':r'duct|bag','whoosh':r'blocking|fireblast|knife|whip|punch','flute-breath':r'police|referee|train|kettle|human','creak-stretch':r'flail|rat|coffee|duck\w*|wheels|cans?|mouse|toy|dog|brakes?','drops':r'shampoo|tissue|shower|pour\w*|faucet|kitchen'}
random.seed(7);used=set();out=[]
for n,q,g,rx,need,a,b,mus in C:
    c=[]
    for k,v in I.items():
        if k in used or k not in S or 'zero' not in v['license']:continue
        L=lab.get(k,set())
        if L&NO or (not mus and L&MU):continue
        d=(S[k][1]-44)/88200
        if not a<=d<=b*1.0:continue
        t=(v['title']+' '+' '.join(v['tags'])).lower().replace('_',' ').replace('-',' ');t=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])',' ',t)
        T=re.sub(r'[_\-\d.]+',' ',re.sub(r'(?<=[a-z])(?=[A-Z])',' ',v['title'])).lower();DD=T+' '+re.sub(r'<[^>]+>|[_\-\d]',' ',v['description'][:90]).lower()
        if rx and not re.search(rx,DD):continue
        if n in('rain','stream','wind','thunder') and not re.search(r'rain|driz|storm|shower|river|stream|brook|creek|water|wind|gust|breeze|thunder|flow|fall|agua|aigua|viento|wild|temporale|lluvia|chuva|spring',DD):continue
        if re.search(BAD,T) or (n in X and re.search(r'\b('+X[n]+r')\b',t if n in('leaves','bark-timber','harp-pluck','stream') else T)):continue
        if need and not L&need:continue
        if rx and not re.search(rx,t):continue
        inT=bool(rx and re.search(rx,T))
        c.append((not inT,random.random(),k))
    c.sort();per=collections.Counter();take=[]
    for m in(6,14,999):                              # spread over recordists first
        for x in c:
            if len(take)>=q*1.35:break
            if x[2] in used or per[I[x[2]]['uploader']]>=m:continue
            per[I[x[2]]['uploader']]+=1;used.add(x[2]);take.append(x[2])
    out+=[dict(id=k,cat=n,group=g,split=S[k][0],size=S[k][1],title=I[k]['title'],tags=I[k]['tags'],uploader=I[k]['uploader'],quota=q) for k in take]
    print(f'{n:18s} pool {len(c):4d} took {len(take):3d} |',' ; '.join(I[k]['title'][:22] for k in take[:(99 if g=='botanical' else 14)]))
json.dump(out,open('picked.json','w'));print(len(out),sum(o['size'] for o in out)/1e6,'MB')
