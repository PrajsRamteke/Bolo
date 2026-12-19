"""Small, offline, lexicon-based pronunciation pass for Hindi narration.

Unknown words (e.g. English, brand names) stay in Latin script. Callers can
show the returned text for corrections, then synthesize it in literal mode.
"""

import re


# Each entry is a spoken form followed by common Roman spellings. Keep the
# original English words in a code-switched sentence, e.g. "office" or "free".
_LEXICON = """
मैं:mai,main मैंने:maine,mainne,mene मेरा:mera मेरी:meri मेरे:mere मुझ:mujh
मुझसे:mujhse,mujse मुझे:mujhe,muje,mujhey मुझको:mujhko,mujko हम:hum,ham
हमें:hume,humein,hame,hamein हमने:humne,hamne हमारा:humara,hamara हमारी:humari,hamari
हमारे:humare,hamare हमसे:humse,hamse तू:tu तुझे:tujhe,tuje तेरा:tera तेरी:teri
तेरे:tere तुम:tum तुमने:tumne तुमसे:tumse तुम्हें:tumhe,tumhein
तुम्हारा:tumhara,tumhaara तुम्हारी:tumhari तुम्हारे:tumhare आप:aap,ap आपने:aapne
आपको:aapko,apko आपसे:aapse,apse आपका:aapka,apka आपकी:aapki,apki आपके:aapke,apke
खुद:khud अपना:apna अपनी:apni अपने:apne अपनों:apno,apnon ये:ye,yeh यह:yah
वो:wo,vo,woh,voh वह:vah यही:yahi,yehi वही:wahi,wohi,vohi इस:is इसे:ise इसका:iska
इसकी:iski इसके:iske इसमें:isme,ismein इसी:isi इससे:isse इसने:isne उस:us उसे:use,ussey
उसको:usko उसका:uska उसकी:uski उसके:uske उससे:usse उसने:usne उसी:usi उसमें:usme,usmein
इन:in इन्हें:inhe,inhein इनमें:inme,inmein इनका:inka इनके:inke इनकी:inki उन:un
उन्हें:unhe,unhein उन्होंने:unhone,unhonhe उनकी:unki उनके:unke उनका:unka उनको:unko
उनसे:unse उनमें:unme,unmein किसी:kisi,kisee कोई:koi,koyi,koy कुछ:kuch,kuchh
हर:har,harr सब:sab सभी:sabhi सबने:sabne सबको:sabko सबके:sabke सबसे:sabse सबका:sabka
सबकी:sabki दोनों:dono,donon

का:ka,kaa की:ki,kee के:ke को:ko ने:ne में:mein,me,mey पे:pe पर:par से:se तक:tak
लिए:liye,lie,liyeh साथ:saath,sath और:aur,or या:ya
क्योंकि:kyunki,kyonki,kyuki,kyoki,kyunke लेकिन:lekin मगर:magar परंतु:parantu
बल्कि:balki तो:to,toh भी:bhi,bhee ही:hi,hee अब:ab,abb अभी:abhi अभी-अभी:abhiabhi
फिर:phir,fir फिर_भी:phirbhi,firbhi जब:jab तब:tab जबसे:jabse तभी:tabhi,tbhi
अगर:agar,agr,aggar तो_भी:tohbhi जैसे:jaise,jesey,jese जैसा:jaisa,jesa जैसी:jaisi,jesi
वैसे:waise,vaise,wese ऐसे:aise,ese ऐसा:aisa,esa ऐसी:aisi,esi इसलिए:isliye
इसीलिए:isiliye ताकि:taaki,taki वरना:warna,varna चाहें:chahein शायद:shayad,shaayad
ज़रूर:zaroor,zarur,jarur,jaroor ज़रूरी:zaroori,zaruri,jaruri
ज़रूरत:zaroorat,zarurat,jarurat सिर्फ:sirf,sirph बस:bas बिल्कुल:bilkul,bilkhul
बिना:bina नहीं:nahi,nahin,nahee,nhi,nahii,nhin न:na मत:mat हाँ:haan,han,haa है:hai,h
हैं:hain,hein,haein हूँ:hun,hoon,hu हो:ho था:tha थी:thi थे:the थीं:theen होना:hona
होने:hone होता:hota होती:hoti होते:hote होगा:hoga होगी:hogi होंगे:honge हुआ:hua,huwa
हुई:hui,huyi हुए:hue,huye रहा:raha,rha रही:rahi,rhi रहे:rahe,rhe रहना:rehna,rahna
रहता:rehta,rahta रहती:rehti,rahti रहते:rehte,rahte रह:reh,rah रहो:raho सकता:sakta,skta
सकती:sakti,skti सकते:sakte,skte सकूँ:sakun,sakoon,saku चाहता:chahta,chaahta,chaahata
चाहती:chahti,chaahti चाहते:chahte,chaahte
चाहिए:chahiye,chahie,chahiyeh,chaiye,chahiyein चाहा:chaha,chaaha चाहो:chaho,chaaho
पड़ता:padta पड़े:pade पड़ेगा:padega

क्या:kya,kyaa क्यों:kyun,kyu,kyon,kyo कब:kab कहाँ:kahan,kahaan कैसे:kaise,kese
कैसा:kaisa,kesa कैसी:kaisi,kesi कौन:kaun,kon किस:kis किसने:kisne किसको:kisko
किसके:kiske किसकी:kiski किसका:kiska कितना:kitna,kitnaa कितनी:kitni कितने:kitne
यहाँ:yahan,yahaan,yaha यहां:yhaan वहाँ:wahan,vahan,wahaan,waha,vaha वहीं:wahin
यहीं:yahin कहीं:kahin,kahi,kaheen कभी:kabhi,kabi,kbhi हमेशा:hamesha,humesha
अक्सर:aksar जो:jo जिसे:jise,jisey जिसने:jisne जिसका:jiska जिसको:jisko जिसके:jiske
जिसकी:jiski जहाँ:jahan,jahaan,jaha जैसा:jaisaa जितना:jitna जितनी:jitni इतना:itna
इतनी:itni इतने:itne उतना:utna उतनी:utni

कर:kar,kr करो:karo करना:karna,krna करने:karne,krne करता:karta,krta करती:karti,krti
करते:karte,krte किया:kiya,kiyaa,kia किए:kiye करके:karke,krke,karkey
करूँ:karun,karoon,karu करोगे:karoge करूँगा:karunga,karoonga करेगी:karegi करेगा:karega
करेंगे:karenge करें:karein,karen करे:kare कीजिए:kijiye,kijie करिए:kariye चल:chal
चलो:chalo चलना:chalna चला:chala,chalaa चली:chali चले:chale जा:ja,jaa जाना:jana,jaana
जाते:jaate,jate जाता:jaata,jata जाती:jaati,jati जाने:jaane,jane जाओ:jao,jaao
जाए:jaye,jaaye जाएँ:jayein जाएंगे:jayenge,jaayenge जाएगा:jayega,jaayega
जाएगी:jayegi,jaayegi गया:gaya,gya गई:gayi,gai,gyi गए:gaye,gae आ:aa आया:aaya,aya
आई:aayi,aai आए:aaye,aye आना:aana,ana आकर:aakar आता:aata,ata आती:aati,ati आते:aate,ate
आने:aane,ane आएगा:aayega आएगी:aayegi दे:de देना:dena,denaa दी:di,dee दिया:diya,diyaa
दिए:diye देते:dete देता:deta देती:deti देगी:degi देगा:dega देंगे:denge दूँ:doon,dun,du
दीजिए:dijiye ले:le लिया:liya,liyaa ली:li,lee लेना:lena लेकर:lekar लेते:lete लेता:leta
मिल:mil मिला:mila मिली:mili मिले:mile मिलता:milta मिलती:milti मिलने:milne मिलना:milna
मिलकर:milkar मिलेगा:milega मिलेंगे:milenge कह:keh,kah कहा:kaha,kahaa कहते:kehte,kahte
कहता:kehta,kahta कहती:kehti,kahti कहना:kehna,kahna कहने:kehne,kahne
पूछा:pucha,poocha,poochha,puchha,poochhaa पूछो:pucho,poocho पूछना:puchna,poochna
बताया:bataya बता:bata बताओ:batao बताना:batana बताता:batata बोल:bol बोला:bola बोली:boli
बोलना:bolna सुन:sun सुना:suna सुनो:suno सुनाई:sunai सुनना:sunna सुनती:sunti
सुनते:sunte देख:dekh देखो:dekho देखा:dekha देखी:dekhi देखना:dekhna देखकर:dekhkar
देखते:dekhte देखिए:dekhiye दिखा:dikha दिखता:dikhta सोच:soch सोचा:socha सोचता:sochta
सोचती:sochti सोचते:sochte सोचो:socho सोचिए:sochiye सोचने:sochne सोचकर:sochkar लगा:laga
लगी:lagi लगे:lage लग:lag लगता:lagta लगती:lagti लगते:lagte पता:pata,pta
समझ:samajh,samjh समझा:samjha समझने:samajhne समझो:samjho समझना:samajhna,samjhna
जान:jaan,jan जानते:jaante,jante जानता:jaanta,janta जानती:jaanti,janti जानना:jaanna
मान:maan माना:maana मना:mana माँगा:maanga,manga माँगता:maangta,mangta माँग:maang
माँगने:maangne,mangne खरीद:khareed,kharid ख़रीदा:khareeda,kharida बना:bana बन:ban
बनाता:banata बनाना:banana बनाने:banane बनाए:banaye बनाई:banai,banaayi,banayi
बनाया:banaya बनी:bani बनेंगे:banenge बदल:badal बदलना:badalna बदलने:badalne बदली:badli
बदला:badla रख:rakh रखा:rakha रखो:rakho रखूँ:rakhun,rakhoon,rakhu रखना:rakhna
छोड़:chhod,chod छोड़ना:chhodna छोड़ा:chhoda,choda छोड़कर:chhodkar जोड़:jod रुक:ruk
भूल:bhool,bhul भूला:bhoola बेच:bech देने:dene देनी:deni लौटा:lauta,lota
लौटाकर:lautakar,loutakar,lotakar चुकाए:chukaye,chukaaye चुकाऊँ:chukaun,chukaoon,chukau
चुकाना:chukana चुका:chuka चुना:chuna कट:kat पढ़:pad,padh पढ़ा:padha,padhaa
पढ़ने:padhne पढ़ना:padhna जीना:jeena जीते:jeete जीता:jeeta जीत:jeet हार:haar जी:ji,jee
चाहिए:chaahiye शुरू:shuru,shuroo शुरुआत:shuruaat,shuruat ख़त्म:khatam,khatm
चुकाऊँगा:chukaunga,chukaoonga बढ़ाने:badhane,badhaane बढ़:badh बढ़ना:badhna
बढ़े:badhe बढ़ा:badha रहकर:rehkar,rahkar भूलना:bhoolna,bhulna
बताएँगे:batayenge बताएँ:batayein बताया:batayaa सीख:seekh,sikh सीखना:seekhna
सीखा:seekha सीखी:seekhi लिख:likh लिखा:likha लिखना:likhna लिखी:likhi
बचा:bacha,bachaa बचाना:bachana बचपन:bachpan पूछ:pooch,puch
लगाना:lagana लेना:lenaa बदलता:badalta बदलती:badalti बदलते:badalte
खो:kho खोया:khoya ढूँढ:dhoondh पूरी:pooree ग़लत:ghalat खुला:khula

एक:ek,aik,eik दो:do तीन:teen,tin चार:chaar,char पाँच:paanch,panch,paach
छह:chhe,chhah,cheh सात:saat आठ:aath नौ:nau दस:das,dus ग्यारह:gyaarah,gyarah
बारह:baarah,barah पंद्रह:pandrah बीस:bees,bis तीस:tees चालीस:chalis,chaalis
पचास:pachaas,pachas सौ:sau हज़ार:hazaar,hazar,hajaar,hajar
हज़ारों:hazaaron,hazaron,hazaaro,hazaro लाख:laakh,lakh लाखों:laakhon,lakhon
करोड़:crore,karod,karor,karodh करोड़ों:crores,karodon रुपया:rupaya,rupya
रुपये:rupaye,rupay,rupye,rupe रुपए:rupae पैसा:paisa पैसे:paise,paiseh
पैसों:paison,paiso पहला:pehla,pahla पहली:pehli,pahli पहले:pehle,pahle
दूसरे:doosre,dusre दूसरा:doosra,dusra दूसरी:doosri,dusri तीसरा:teesra बार:baar,bar
दिन:din दिनों:dino,dinon आज:aaj,aj कल:kal परसों:parso,parson सुबह:subah,subha
शाम:shaam,sham रात:raat,rat दोपहर:dopahar साल:saal,sal सालों:saalon,saalo महीना:mahina
महीने:mahine हफ़्ते:hafte समय:samay वक़्त:waqt,vakt,wakt पल:pal देर:der जल्दी:jaldi
बाद:baad,bad आगे:aage,age पीछे:peeche,piche नीचे:neeche,niche ऊपर:upar
बाहर:bahar,baahar अंदर:andar पास:paas,pas दूर:door,dur बीच:beech,bich तरह:tarah,tara
तरफ:taraf बारे:baare,bare सामने:saamne,samne अगले:agle अगली:agli अगला:agla
पिछले:pichle,pichhle पिछली:pichli,pichhli पिछला:pichla,pichhla बदले:badle
बजे:baje मिनट:minat लंबा:lamba बड़ी:badee ख़राब:kharab,kharaab

नाम:naam,nam कहानी:kahani,kahaani कहानियाँ:kahaniyan बात:baat,bat
बातें:baatein,baate,batein ज़िंदगी:zindagi,jindagi,zindgi,jindgi दुनिया:duniya,dunia
जीवन:jeevan,jivan आदमी:aadmi,admi इंसान:insaan,insan लोग:log लोगों:logon,logo
आदत:aadat,adat दोस्त:dost दोस्तों:dosto,doston दोस्ती:dosti लड़का:ladka लड़की:ladki
बच्चे:bacche,bachche बच्चा:baccha,bachcha माँ:maa,ma पापा:papa पिता:pita भाई:bhai
बहन:behen,bahan परिवार:parivar,parivaar घर:ghar शहर:sheher,shahar,shehar गाँव:gaon
रास्ता:rasta,raasta रास्ते:raaste,raste नौकरी:naukri काम:kaam कामयाब:kaamyab,kamyab
मेहनत:mehnat मदद:madad सवाल:sawal,sawaal जवाब:jawab,jawaab,javab
सच्चाई:sachchai,sachai सच:sach,sachh सच_में:sachmein सचमुच:sachmuch झूठ:jhooth,jhut
वजह:wajah,vajah,wajha,waja मतलब:matlab असली:asli सपना:sapna सपने:sapne दिल:dil
दिमाग:dimaag,dimag मन:mann,man प्यार:pyaar,pyar खुश:khush खुशी:khushi डर:dar,darr
दर्द:dard ग़लती:galti याद:yaad,yad उम्मीद:ummeed,ummid भरोसा:bharosa मौका:mauka,maauka
हालात:halaat,halat अनजान:anjaan,anjan जेब:jeb कर्ज़:karz,karj,qarz
हैरान:hairan,hairaan चुपचाप:chupchap,chupchaap चुप:chup मुफ़्त:muft
वापस:wapas,vapas,waapas नया:naya नई:nayi,nai पुराने:purane पुरानी:purani पुराना:purana
अच्छा:achha,accha,acha,achcha अच्छी:achhi,acchi,achi,achchhi
अच्छे:achhe,acche,ache,achche बुरा:bura बुरी:buri सही:sahi,sahii गलत:galat
छोटा:chota,chhota छोटे:chote,chhote छोटी:choti,chhoti बड़ा:bada बड़ी:badi बड़े:bade
बहुत:bahut,bohot,bohut,bahot,bhot,bht ज़्यादा:zyada,jyada,zyaada थोड़ा:thoda
थोड़ी:thodi थोड़े:thode पूरा:poora,pura पूरी:poori,puri पूरे:poore,pure सबसे:sabsey
आसान:aasaan,asan,asaan,aasan मुश्किल:mushkil अलग:alag,alg ख़ास:khaas,khas ख़ासकर:khaaskar
कम:kam,kamm अकेले:akele अकेला:akela नमस्ते:namaste,namastey नमस्कार:namaskar
शुक्रिया:shukriya धन्यवाद:dhanyavaad,dhanyawad,dhanyavad बधाई:badhai
हिंदी:hindi हिंदुस्तान:hindustan,hindustaan भारत:bharat,bhaarat भारतीय:bharatiya,bhartiya
सफलता:safalta,safaltaa मेहनती:mehnati हिम्मत:himmat कोशिश:koshish मेहनत:mehanat
ताक़त:taakat,takat मंज़िल:manzil सफ़र:safar रास्तों:raston,raaston रुकना:rukna
बीच:beechh ख़ुशियाँ:khushiyan मज़ा:maza,maja उम्मीदें:ummeedein यादें:yaadein
सुंदर:sundar कमाल:kamaal अमीर:ameer,amir ग़रीब:gareeb,garib यार:yaar,yar
ज़रा:zara,jara ज़िंदगी:zindagee हाँ:ha बोलते:bolte बोलो:bolo
वाला:wala,waala,vala वाली:wali,waali,vali वाले:wale,waale,vale
सा:sa सी:si सुनाने:sunane,sunaane सुनाना:sunana,sunaana सुनाता:sunata
सुनाऊँगा:sunaunga सुनाओ:sunao सुनिए:suniye सुनते:suntey सुनाएँगे:sunayenge
लाया:laya लायी:layi लाए:laaye लाना:lana,laana
मिलकर:milke चली:chalee चलता:chalta चलते:chalte चलती:chalti
जिस:jis बातों:baaton,bato,baato
किस्मत:kismat शहरों:shehron हक़:haq,hak
स्पष्ट:spasht रंग:rang सचाई:sachayi बढ़िया:badhiya,badiya
सोची:sochi,sochee निकाल:nikal,nikaal निकलने:nikalne
निकालना:nikalna,nikaalna निकला:nikla निकली:nikli निकले:nikle
महँगी:mehngi,mahngi,mahengi,mehengi महँगा:mehnga,mahnga,mahenga,mehenga
सस्ता:sasta सस्ती:sasti ख़रीदी:kharidi,khareedi ख़रीदना:kharidna,khareedna
तबीयत:tabiyat दफ़्तर:daftar काफ़ी:kaafi,kafi
अचानक:achanak,achaanak साँस:saans चाय:chai कहानी:kaahani
ध्यान:dhyan,dhyaan रखिए:rakhiye पढ़ाई:padhai,padhaai ज़माना:zamana
सुबह:subeh रोटी:roti मुस्कुराकर:muskurakar,muskuraakar मुस्कुराए:muskuraye
हँसकर:hanskar,haske,haskar हँसने:hasne,hansne समझी:samjhi लगीं:lagin
पहुँचा:pahuncha,pahucha पहुँची:pahunchi पहुँचे:pahunche
बताने:batane,batanein छुपा:chhupa,chupa
चिंता:chinta इंतज़ार:intezaar,intezar,intzar कुछ:kucch
करनी:karni करना:karnaa करवा:karwa,karva करवाना:karwana समझाया:samjhaya
सीधे:seedhe,sidhe आखिर:aakhir,akhir फैसला:faisla फ़ैसला:faisalaa
दोबारा:dobara,dobaara आवाज़:aawaz,awaaz,aawaaz,awaz फिर_से:phirse
सवाल:savaal पूछते:puchte,poochte,puchhte पूछने:puchne,poochne
सुबह-सुबह:subahsubah रातों:raaton,raato यक़ीन:yakeen,yakin बार-बार:baarbaar,barbar
उस:uss उसी:ussi इस:iss इसी:issi इसका:isska उसके:usske उससे:ussse
इसमें:issme,issmein,ismey उसमें:ussme,ussmein उसने:ussne
इतना:itnaa वहाँ:vahaan,waahan थी:thee
"""

_WORDS = {
    alias: form.replace("_", " ")
    for entry in _LEXICON.split()
    for form, aliases in [entry.split(":")]
    for alias in aliases.split(",")
}

# Neither English homographs nor common names/abbreviations should be enough
# to switch an entire English sentence to Hindi.
_AMBIGUOUS = set("""
aa ab ache agar age aj amir ana ap ate aye bad ban banana bar bare bat beech bees
bharat bis char crore crores das de dee der di din dino do doon door du dun fir h
ha ham han hi hindi ho hone hu hue hum hun in is jab jan jane jo karen kat kia koi
lag lakh le lee lena li lie log logo logon ma main maine man mana manga mat
matlab me mere mil mila mile na ne niche or pad pal papa par parson pe pita
pure rang rat sa sal sham si sikh sun tab tara teen tees the tin to un us use vale ya ye zara
""".split())
_ENGLISH = set("""
a an and are as at be been but by can could did does don't for from get has
have he her here him his how i if i'm it it's its just let like my need of
on our please she should so some that their them they this those was we
were what when where which who why will with would you your
""".split())

_SMALL = """
शून्य एक दो तीन चार पाँच छह सात आठ नौ
दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस
बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस
तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस
चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास
पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ
साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर
सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्नासी
अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी
नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे
""".split()
_SCALES = (
    (10**11, "खरब"), (10**9, "अरब"), (10**7, "करोड़"),
    (10**5, "लाख"), (1000, "हज़ार"), (100, "सौ"),
)


def _cardinal(n):
    parts = []
    for scale, name in _SCALES:
        count, n = divmod(n, scale)
        if count:
            parts.extend((_SMALL[count], name))
    if n or not parts:
        parts.append(_SMALL[n])
    return " ".join(parts)


def _digits(s):
    return " ".join(_SMALL[int(d)] for d in s)


_CURRENCY = re.compile(r"^(?:₹|rs\.?|inr)[ \t]*", re.IGNORECASE)


def _number(token, scale):
    amount, currency = _CURRENCY.subn("", token.rstrip("% \t"))
    whole, _, fraction = amount.replace(",", "").partition(".")
    if len(whole) > 13 or (len(whole) > 1 and int(whole[0]) == 0):
        spoken = _digits(whole)
    elif len(whole) >= 10 and not currency and "," not in amount:
        spoken = _digits(whole)  # Most likely a phone number or identifier.
    else:
        spoken = _cardinal(int(whole))

    if currency and not scale and len(fraction) <= 2:
        spoken += " रुपया" if spoken == "एक" else " रुपये"
        paise = int(fraction.ljust(2, "0"))
        if paise:
            spoken += " और " + _cardinal(paise) + (" पैसा" if paise == 1 else " पैसे")
    else:
        if fraction:
            spoken += " दशमलव " + _digits(fraction)
        if currency:
            spoken += " " + scale + " रुपये" if scale else " रुपये"
    if token.endswith("%"):
        spoken += " प्रतिशत"
    return spoken


# Consume opaque tokens and decimal points before looking for sentence ends.
# Unmatched spaces and punctuation pass through verbatim.
_TOKEN = re.compile(
    r"""
    (?P<opaque>
        (?:https?://|www\.)[^\s।]+
        | [@\#][\w.]+
        | \b[\w.+-]{1,64}@[\w.-]+
        | (?:[a-z]\.){2,}
        | (?:[a-z]+\d|\d+[a-z])[a-z0-9_-]*
        | \d{1,4}(?:[:/-]\d{1,4}){1,2}
    )
    | (?P<number>(?:₹[ \t]*|(?:rs\.?|inr)[ \t]*)?
        (?:\d{1,3}(?:,\d{2,3})*,\d{3}(?!\d)|\d+)(?:\.\d+)?(?:[ \t]*%)?)
    | (?P<word>[a-z]+(?:['’][a-z]+)*)
    | (?P<hindi>[\u0900-\u0963\u0970-\u097f]+)
    | (?P<stop>[.!?।॥…\n]+)
    | (?P<other>[ \t]+|.)
    """,
    re.VERBOSE | re.IGNORECASE,
)


def _english_context(word, before, after):
    """Keep the common English readings inside a mixed sentence."""
    if word == "use":
        return (after.startswith(("kar", "kr", "kiy", "कर", "किय")) or
                after in _ENGLISH or before in _ENGLISH)
    if word == "hi" and not before:
        return True
    if word == "me" and before in {"ask", "call", "give", "help", "tell", "show"}:
        return True
    if word == "main" and after in {"point", "road", "reason", "idea", "character", "goal"}:
        return True
    if word == "ab":
        return False
    if word in {"is", "in", "to", "do"} and after == "the":
        return True
    if word == "main" and before == "the":
        return True
    if word == "the" and before in {"in", "is", "to", "do", "use"}:
        return True
    if word == "to" and before in {"want", "need", "like", "how", "going", "try"}:
        return True
    if word == "do" and before == "to" and after not in _WORDS:
        return True
    if before in _ENGLISH or after in _ENGLISH:
        return True
    if word == "the" and after and after not in _WORDS and after.isascii():
        return True
    if word in {"is", "in", "to", "or", "do", "us"}:
        return (before.isalpha() and before.isascii() and before not in _WORDS and
                after.isalpha() and after.isascii() and after not in _WORDS)
    return False


def _sentence(tokens, force):
    parts = [m[0] for m in tokens]
    indexes = [i for i, m in enumerate(tokens) if m.lastgroup not in {"stop", "other"}]
    words = [parts[i].lower() for i in indexes]
    roman_hindi = any(word in _WORDS and word not in _AMBIGUOUS for word in words)
    if not force and not roman_hindi and not any(
        m.lastgroup == "hindi" or
        (m.lastgroup == "number" and (_CURRENCY.match(m[0]) or re.search("[०-९]", m[0])))
        for m in tokens
    ):
        return "".join(parts)

    all_caps = roman_hindi and "".join(parts).isupper()
    for j, i in enumerate(indexes):
        word = words[j]
        before = words[j - 1] if j else ""
        after = words[j + 1] if j + 1 < len(words) else ""
        if tokens[i].lastgroup == "number":
            scale = ""
            if _CURRENCY.match(word) and _WORDS.get(after, after) in {"हज़ार", "लाख", "करोड़"}:
                next_index = indexes[j + 1]
                if "".join(parts[i + 1:next_index]).isspace():
                    scale = _WORDS.get(after, after)
                    parts[i + 1:next_index + 1] = [""] * (next_index - i)
            parts[i] = _number(parts[i], scale)
        elif parts[i] and word in _WORDS:
            if not all_caps and parts[i].isupper() and word in _AMBIGUOUS and len(word) <= 3:
                continue  # e.g. US, IN
            if not force and word in _AMBIGUOUS:
                if before and "".join(parts[indexes[j - 1] + 1:i]).strip():
                    before = ""
                if after and "".join(parts[i + 1:indexes[j + 1]]).strip():
                    after = ""
                if _english_context(word, before, after):
                    continue
            if word == "mein" and not j:
                parts[i] = "मैं"
            elif word == "ki" and j and parts[indexes[j - 1]] in {
                "कहा", "लगा", "पूछा", "बताया", "सोचा", "चला", "है", "था", "थी", "होता",
            }:
                parts[i] = "कि"
            else:
                parts[i] = _WORDS[word]
    return "".join(parts)


def normalize(text: str, mode: str = "auto") -> str:
    """Prepare speech without changing paragraph breaks or punctuation.

    auto detects Hindi per sentence. hindi always expands known Roman words
    and numbers. literal bypasses the pass, including all whitespace changes.
    """
    if mode == "literal":
        return text
    if mode not in ("auto", "hindi"):
        raise ValueError("mode must be auto, hindi or literal")

    output = []
    sentence = []
    for match in _TOKEN.finditer(text):
        sentence.append(match)
        if match.lastgroup == "stop":
            output.append(_sentence(sentence, mode == "hindi"))
            sentence = []
    if sentence:
        output.append(_sentence(sentence, mode == "hindi"))
    return "".join(output)
