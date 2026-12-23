# Qanday ishlaymiz

`main` himoyalangan: unga hech kim to'g'ridan-to'g'ri kod yubormaydi. Har bir o'zgarish Pull Request (PR) orqali kiradi.

## 1. Vazifani oling

Vazifalar **Issues** bo'limida. O'zingizga biriktirilgan vazifani oching va talablarini o'qing.

## 2. Branch oching

Nom doim `feature/ism/vazifa` ko'rinishida, kichik lotin harflari va chiziqcha bilan:

```
feature/ali/player-movement
feature/vali/enemy-system
```

```bash
git checkout main
git pull
git checkout -b feature/ismingiz/vazifa-nomi
```

Boshqacha nomdagi branch'ni GitHub qabul qilmaydi. Faqat o'z ismingizdagi branch'da ishlang.

## 3. Kod yozing va yuboring

```bash
git add fayl-nomi
git commit -m "O'yinchi yurishi qo'shildi"
git push -u origin feature/ismingiz/vazifa-nomi
```

Har commit bitta tugallangan qadam bo'lsin.

## 4. PR oching

GitHub'da **Compare & pull request** tugmasini bosing va shablonni to'ldiring. `Closes #12` deb yozsangiz, PR birlashganda vazifa o'zi yopiladi.

## 5. Tekshiruvdan o'ting

PR birlashishi uchun:

- mentor tasdig'i kerak;
- barcha izohlarga javob berilib, suhbatlar yopilgan bo'lishi kerak;
- yangi commit yuborsangiz, oldingi tasdiq bekor bo'ladi va qayta ko'riladi.

Force-push qilish va `main` ni o'chirish yopiq.

## Taqiqlangan narsalar

- Parol, token, `.env` fayl va shaxsiy ma'lumotni yuborish. Repo ochiq, uni hamma ko'radi.
- Boshqa o'yinlardan olingan model, tekstura, musiqa va logotiplar. Faqat o'zimiz yasagan yoki litsenziyasi ruxsat bergan fayllar.
