import unittest

from hinglish import normalize


class HinglishTests(unittest.TestCase):
    def test_railway_story(self):
        self.assertEqual(
            normalize("Ek baar railway station par meri jeb kat gayi.\n"
                      "Mere paas ghar jaane ke paise bhi nahi the."),
            "एक बार railway station पर मेरी जेब कट गई.\n"
            "मेरे पास घर जाने के पैसे भी नहीं थे.",
        )

    def test_office_story(self):
        self.assertEqual(
            normalize("Hamare office mein ek employee kabhi promotion nahi maangta tha. "
                      "Woh pichhle 4 saal se apni company bana raha tha."),
            "हमारे office में एक employee कभी promotion नहीं माँगता था. "
            "वो पिछले चार साल से अपनी company बना रहा था.",
        )

    def test_relationship_story(self):
        self.assertEqual(
            normalize("Maine kabhi usse nahi poocha ki woh kaisi hai. "
                      "Main relationship mein rehkar bhi sirf apne baare mein soch raha tha."),
            "मैंने कभी उससे नहीं पूछा कि वो कैसी है. "
            "मैं relationship में रहकर भी सिर्फ अपने बारे में सोच रहा था.",
        )

    def test_developer_story(self):
        self.assertEqual(
            normalize("Businessman use paid banana chahta tha. "
                      "Lekin agar main ise free rakhoon, to hazaaron logon ki zindagi badal sakti hai!"),
            "Businessman उसे paid बनाना चाहता था. "
            "लेकिन अगर मैं इसे free रखूँ, तो हज़ारों लोगों की ज़िंदगी बदल सकती है!",
        )

    def test_devanagari_with_english(self):
        script = "हमारे office में एक employee कभी promotion नहीं माँगता था।"
        self.assertEqual(normalize(script), script)
        self.assertEqual(normalize("Mera नाम Arjun है।"), "मेरा नाम Arjun है।")

    def test_first_person_and_location(self):
        self.assertEqual(
            normalize("Mein office mein hoon. MAIN GHAR MEIN HOON."),
            "मैं office में हूँ. मैं घर में हूँ.",
        )

    def test_english_sentence_is_preserved(self):
        text = "Hi! Use the main door. Is this for me or the man in the sun? Do tell us at 5."
        self.assertEqual(normalize(text), text)
        self.assertEqual(normalize("Aaj hi! " + text), "आज ही! " + text)

    def test_embedded_english(self):
        self.assertEqual(
            normalize('Usne kaha, "Tell me what to do." Is app ko use karna aasan hai.'),
            'उसने कहा, "Tell me what to do." इस app को use करना आसान है.',
        )
        self.assertEqual(
            normalize("Today is the day jab hum AI aur US ki baat karenge."),
            "Today is the day जब हम AI और US की बात करेंगे.",
        )
        self.assertEqual(normalize("वो US में रहते हैं।"), "वो US में रहते हैं।")

    def test_punctuation_and_spacing(self):
        self.assertEqual(
            normalize("  Hey Arjun, is video mein kya hai?\n\n“Sach… ya jhooth!”  "),
            "  Hey Arjun, इस video में क्या है?\n\n“सच… या झूठ!”  ",
        )

    def test_spoken_amounts(self):
        self.assertEqual(
            normalize("Usne ₹1,00,00,000 ka offer diya. Phir ₹1.5 crore ka."),
            "उसने एक करोड़ रुपये का offer दिया. फिर एक दशमलव पाँच करोड़ रुपये का.",
        )
        self.assertEqual(
            normalize("₹1.05 aur Rs. ५० ke liye 10.5% discount."),
            "एक रुपया और पाँच पैसे और पचास रुपये के लिए दस दशमलव पाँच प्रतिशत discount.",
        )
        self.assertEqual(normalize("₹2 लाख"), "दो लाख रुपये")

    def test_numbers_and_leading_zeroes(self):
        self.assertEqual(
            normalize("Mera code 007 hai. Mujhe 9876543210 par call karo."),
            "मेरा code शून्य शून्य सात है. मुझे नौ आठ सात छह पाँच चार तीन दो एक शून्य पर call करो.",
        )
        self.assertEqual(
            normalize("2026 mein २१ saal, 11 mahine aur 0 din."),
            "दो हज़ार छब्बीस में इक्कीस साल, ग्यारह महीने और शून्य दिन.",
        )
        self.assertEqual(normalize("99, 100, 101", "hindi"), "निन्यानवे, एक सौ, एक सौ एक")

    def test_protected_tokens(self):
        self.assertEqual(
            normalize("Mujhe jane+me@example.com par 10:30 tak mail karna. "
                      "Yeh https://example.com/hi?code=123 aur A12B3 hai."),
            "मुझे jane+me@example.com पर 10:30 तक mail करना. "
            "ये https://example.com/hi?code=123 और A12B3 है.",
        )

    def test_modes(self):
        script = "  Main 42\r\n"
        self.assertEqual(normalize(script), script)
        self.assertEqual(normalize(script, "hindi"), "  मैं बयालीस\r\n")
        raw = "Aaj 42 saal ki कहानी!\r\n "
        self.assertEqual(normalize(raw, "literal"), raw)
        self.assertEqual(normalize(""), "")
        with self.assertRaises(ValueError):
            normalize("text", "invalid")


if __name__ == "__main__":
    unittest.main()
