import zipfile,re,shutil,sys
src=sys.argv[1]; dst=src+'.tmp'
zin=zipfile.ZipFile(src); zout=zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    data=zin.read(it.filename)
    if it.filename=='word/settings.xml':
        s=data.decode()
        m=re.search(r'<w:(alignBordersAndEdges|bordersDoNot\w+|gutterAtTop|hideSpellingErrors|hideGrammaticalErrors|activeWritingStyle|proofState|formsDesign|attachedTemplate|linkStyles|stylePane\w+|documentType|mailMerge|revisionView|trackRevisions|doNotTrack\w+|documentProtection|autoFormatOverride|styleLock\w+|defaultTabStop|autoHyphenation|consecutiveHyphenLimit|hyphenationZone|doNotHyphenateCaps|showEnvelope|summaryLength|clickAndTypeStyle|defaultTableStyle|evenAndOddHeaders)\b',s)
        s=s[:m.start()]+'<w:mirrorMargins/>'+s[m.start():]; data=s.encode()
    if it.filename=='word/document.xml':
        s=data.decode()
        fp='<w:footnotePr><w:numFmt w:val="lowerLetter"/><w:numRestart w:val="eachPage"/></w:footnotePr>'
        s=re.sub(r'(<w:sectPr[^>]*>(?:(?!</w:sectPr>).)*?)(<w:type |<w:pgSz)',lambda m:m.group(1)+fp+m.group(2),s,flags=re.S)
        data=s.encode()
    if it.filename.startswith('word/header'):
        s=data.decode()
        for ph,sw,st in (('CHAPFIRST','','ChapRef'),('CHAPLAST',' \\l','ChapRef')):
            s=re.sub(r'<w:r>((?:(?!</w:r>).)*?)<w:t[^>]*>'+ph+r'</w:t></w:r>',
              lambda m:'<w:fldSimple w:instr=" STYLEREF &quot;'+st+'&quot;'+sw+' "><w:r>'+m.group(1)+'<w:t>1</w:t></w:r></w:fldSimple>',s,flags=re.S)
        data=s.encode()
    if not it.filename.endswith('/'): zout.writestr(it,data)
zout.close(); shutil.move(dst,src)
