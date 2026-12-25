import re,unicodedata,pykakasi
K=pykakasi.kakasi()
def rom(s):
    """phoneme-like string with stretched vowels removed"""
    s=unicodedata.normalize('NFKC',s)
    s=re.sub(r'[っッ]+(?=[^\w]|$)','',s);s=re.sub(r'[^\w]','',s)
    for a,b in (('Ear Sense','イヤーセンス'),('EAR SENSE','イヤーセンス'),('Final Quest','ファイナルクエスト'),('FinalQuest','ファイナルクエスト'),('13','サーティン'),('GO','ゴー'),('Go','ゴー'),("Lets",'レッツ'),('Let','レッツ')):s=s.replace(a,b)
    s=s.translate(str.maketrans('ぁぃぅぇぉァィゥェォ','あいうえおアイウエオ')) if not re.search('ファ|フィ|ティ|フェ|ディ',s) else s
    s=re.sub('[っッー~〜]+$','',s).replace('ー','').replace('〜','')
    r=''.join(x['hepburn'] for x in K.convert(s)).lower();r=re.sub('[^a-z]','',r)
    r=r.replace('ou','o').replace('ei','e');r=re.sub(r'([aiueo])\1+',r'\1',r);r=re.sub(r'([bcdfgjkmpqrstvwxyz])\1+',r'\1',r).replace('tch','ch')
    return r.rstrip('h')
def dist(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a):
        p,d[0]=d[0],i+1
        for j,y in enumerate(b):p,d[j+1]=d[j+1],min(d[j+1]+1,d[j]+1,p+(x!=y))
    return d[-1]
def err(want,got):
    a,b=rom(want),rom(got);return dist(a,b)/max(1,len(a))
if __name__=='__main__':
    for a,b in (('もえろぉぉーーっ！！','燃えろー!'),('はじめぇぇーーっ！！','はじめ!'),('さいきょおおっ','最強'),('げんかいとっぱああ','限界突破'),('げきアツだああ','激アツだ'),('とまらねええ','止まらねー'),('イヤーセンス、ファイナルクエスト、サーティーン','イヤーセンス Final Quest 13'),('せいかあーい','正解'),('レッツゴーーッ','Let\'s go!'),('みごとだああ','見事だ'),('おっそーーい','おっそい')):print(rom(a),rom(b),err(a,b))
