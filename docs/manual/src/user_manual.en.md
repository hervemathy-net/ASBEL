---
title: "ASB€L — User Manual"
subtitle: "Accounting and simplified management for Belgian nano-NPOs"
author: "Hervé Mathy"
lang: en
toc-title: "Contents"
---

# Overview

ASB€L is simplified accounting and management software for small Belgian associations (nano-NPOs). It works **entirely offline**: your data stays on your computer and no external server is used. It is free software, released under the GNU GPL version 3 or later.

## What you can do

- keep the **journal** of income and expenses, with their supporting documents;
- import your bank statements and spot balance gaps;
- manage the register of **members** and the follow-up of the dues;
- run sales **campaigns** with order forms and a payment QR code;
- run a **cash counter** during an event (bar, market, stand);
- prepare the general assemblies: notices, voting rules, minutes;
- follow your legal deadlines and tax obligations;
- produce the official documents as PDF: journal, annexes 7 and 8, budget.

## How your data is stored

Each accounting year is saved in a single file with the `.asbel` extension, called a **fiscal year**. It contains the entries, the members, the supporting documents, the governance, etc. You can copy it, archive it or back it up like any other file.

Your preferences (language, theme, font size) belong to your computer and apply to all the fiscal years.

A second kind of file, the **nomad file** (`.pasbel`), is a lightweight version of the fiscal year, limited to the campaigns and the counter. It is used to enter orders or sales on another device (see the Campaigns and Counter chapters).

## The languages

ASB€L exists in French, Dutch, German and English. The acronym of the association adapts to the language: ASBL, VZW, WBO or NPO.

# Getting started

## Create a new fiscal year

Click **New** (Ctrl+Shift+N). A wizard guides you:

1. **The year** of the new fiscal year.
2. **The starting mode**: carry over the data of a previous fiscal year (recommended) or start a completely blank fiscal year.
3. **The opening balances** of the bank and the cash on 1 January.
4. **The items to carry over**: details of the association, carryover, member register, governance templates and minutes, fixed assets register, custom bank import presets.
5. **The starting list of reasons** (those of the previous fiscal year, the default reasons or one of your presets).
6. **The annex files** of the previous fiscal year to import, which you tick one by one.

Then click **Create fiscal year** and choose where to save the `.asbel` file.

![The wizard creating a new fiscal year](images/en/new_fiscal_year.png)

## Open an existing fiscal year

Click **Open** (Ctrl+O) and choose an `.asbel` file. If the file is an encrypted backup, ASB€L asks for its password.

![Request for the password of an encrypted backup](images/en/password_open.png)

If you use a function with no fiscal year open, ASB€L offers to open one or to create one.

## Enter the identity of the association

The **Identity** button lets you enter the name, the enterprise number (CBE), the IBAN and the purpose of the association. This information appears on annex 8, on the receipts and on the official documents of the fiscal year.

![The details of the association](images/en/identity.png)

## The main window

- **At the top**: the **File** menu (create, open, save, export, freeze or unfreeze the fiscal year), the **Identity** and **Help** buttons, and the state of the fiscal year (year, file, status).
- **On the left**: the sidebar, with the ten modules. You can collapse it to its icons with the button provided for that.
- **In the centre**: the selected module.

The modules can also be opened with the keyboard: Ctrl+1 to Ctrl+0 (see the list of shortcuts at the end of the manual).

The **Help** button (F1) opens the guides built into the software. Its **User manual** button opens this manual in your browser, in the language of the interface.

![The help window and its guides](images/en/help.png)

## Save, export, freeze

- **Save** (Ctrl+S) writes the fiscal year in its `.asbel` file. The fiscal year is also saved automatically when you close the application. Before overwriting a file, ASB€L keeps the previous version in a `.bak` copy.
- **Export** saves the fiscal year under another name or in another location.
- **Freeze**: once the accounts have been approved by the general assembly, choose the **Fiscal year active** entry of the **File** menu: it becomes **Fiscal year frozen**. The fiscal year is then read-only: no accidental change is possible. To edit it again, unfreeze it with the same entry.

# Dashboard

The dashboard sums up the active fiscal year:

- the **Bank Account**, **Cash Account** and **Total Treasury** cards, with the net result of the fiscal year;
- the **Next Deadline**, with the number of overdue formalities;
- the **latest entries** of the journal;
- a shortcut to **import a bank statement** (CSV or TXT file from your bank).

![The main window and the dashboard](images/en/dashboard.png)

# Journal

The journal is the core of simplified accounting: every income or expense is recorded with its date, counterparty, reason, subcategory, amount, account (bank or cash) and account of the chart of accounts (PCMN).

![The journal](images/en/journal.png)

## Enter an entry

Click **Cash/bank entry** (Ctrl+N). The chosen **reason** adapts the list of **subcategories** and suggests an account of the chart of accounts. You can attach a **supporting document**: invoice, receipt, statement...

![The entry form of a journal entry](images/en/journal_entry.png)

To edit or delete an entry, select its row in the table, then click **Edit transaction** or **Delete transaction**. If the deleted entry had a supporting document that no other entry uses, that document is deleted with it (ASB€L tells you beforehand).

## Attach a supporting document

Every entry must match a document. Drag a file onto the row of the entry, or use **Existing document** in the form to attach a document already archived in the fiscal year. The **Checks** menu and its **Missing vouchers** entry list the entries without a document.

![The list of the entries without a supporting document](images/en/missing_documents.png)

## Import a bank statement

Click **Import statement** and choose the CSV file downloaded from your bank. For the usual banks (Beobank, Belfius, BNP Paribas Fortis, KBC/CBC, ING, Argenta), ASB€L recognises the file and offers to import it right away or to check the column mapping first. For another bank, create your own preset from the import preset editor (**Tools** menu): the preview updates live.

- **Duplicates** are detected: a transaction that is already present identically is not imported twice.
- The **balances** of the statement are checked. If a line does not follow the previous one, or if the balance of the statement does not match that of the journal, ASB€L warns you: a transaction is probably missing or duplicated.

The entries concerned are marked **in red** in the journal. Use **To review** (**Checks** menu) to jump to the next one, then **Mark as reviewed** to remove the mark once the gap is explained.

![The editor of the bank import presets](images/en/import_presets.png)

## Search and filter

**Search and Filters** (Ctrl+F) lets you search by keyword, period, entry type, amount, reason or subcategory. The result can be exported as a PDF.

![The search and filters of the journal](images/en/journal_search.png)

## The tools of the journal

The **Tools** menu gathers:

- the bank **import presets**;
- the **reasons and categories**: your own lists, which you can save as presets reusable in all the fiscal years;
- the chronological **renumbering**, which puts the sequence numbers back in the order of the dates (the documents follow);
- the **opening balance** of the bank and the cash on 1 January. This change is sensitive: the balance feeds annexes 7 and 8 and the check of the imported statements.

![The management of the reasons and categories](images/en/reasons_categories.png)

# Members and Dues

This module keeps the official register of the members.

![The member register](images/en/members.png)

- **Add Member**, **Edit Member**, **Delete Member**: the record contains the name, the status (effective member, director, chairperson, treasurer, secretary, associate or honorary member), the contact details, the admission date, the amount and the status of the dues.
- **Dues call**: opens in your mail application a prefilled e-mail for the selected member, with the amount, the IBAN and a **structured communication** specific to that member. If the member pays with this communication, the payment is recognised automatically when the bank statement is imported. The amount of the dues must be greater than 0 € and the member must have an e-mail address.
- **Member register**: generates the official register as a PDF.
- **Export Contacts**: exports the list as a CSV file.

![The record of a member](images/en/member_form.png)

When you delete a director or an effective member, ASB€L offers to add a reminder to the calendar: the publication in the Belgian Official Gazette and the update of the UBO register are indeed mandatory.

# Campaigns

A campaign organises a sale with **order forms**, payment by bank transfer and automatic reconciliation.

![The Campaigns module](images/en/campaigns.png)

## Launch a campaign

Click **Launch campaign** and follow the wizard:

1. the name of the campaign and its accounting subcategory;
2. the CSV file of the participants;
3. the catalogue of the products and their prices;
4. the layout of the form (three templates, with an explanatory diagram);
5. your background PDF, created by yourself.

ASB€L generates a PDF with one form per participant. Each form carries a unique **structured communication** and a **SEPA payment QR code**.

![The wizard launching a campaign](images/en/campaign_wizard.png)

![Model 1: two forms per A4 landscape page](images/en/layout_model_1.png)

![Model 2: a left area and a right area](images/en/layout_model_2.png)

![Model 3: one form per A4 page](images/en/layout_model_3.png)

## Follow the orders

- The filter shows the active campaigns, the closed ones or all of them.
- Double-click an order to edit it: form returned or not, quantities, payment status.
- **Add an order form** creates an additional form in a running campaign, for instance for an oversight. Without quantities, you get a blank form to print. With an order, the payment QR code is shown and you can save a payment sheet as a PDF.
- **Reconcile Payments** links the transfers imported into the journal to the orders, thanks to the structured communication. A payment whose amount differs from the order gets the status **Amount to check**.
- **Supplier summary** totals the quantities to order and lists the paid forms.
- **Close Campaign** generates a report as a PDF, attached as a supporting document to the entries concerned. If some orders are not settled, ASB€L warns you.
- **Delete campaign** deletes an order or a whole campaign.

![The editing of an order](images/en/order_edit.png)

![The payment QR code of an order](images/en/payment_qr.png)

## Enter data on another device

**Nomad Export** creates a `.pasbel` file with the running campaigns and the counter session. Open it with **Open** on another device: only the campaigns and the counter are available there. On your return, **Nomad Import** merges the file into the fiscal year. It must concern the same fiscal year. The payment references generated on the other device cannot conflict with those of the main fiscal year.

# Counter

The counter is used to collect the sales of an event, then to close the cash.

![The Counter module](images/en/counter.png)

## Open the counter

Click **Open Counter**, enter the event and the initial cash float, then choose a formula:

- **Formula A, tickets and refreshment bar**: up to three ticket values, defined at opening. You enter the number of tickets sold, the amount is calculated automatically. Payment in cash or by SEPA QR code.
- **Formula B, products and market**: a catalogue of products (name and price) that you build yourself, a basket and an automatically calculated total. Payment in cash, by SEPA QR code or by card.

To edit the configuration of an open session, go back to **Open Counter** then **Edit session**.

![The configuration of the counter](images/en/counter_config.png)

## Collect

**Direct Sale** opens the sales screen of the chosen formula. For a payment by QR code, the customer scans the code, then you confirm with **Payment received**.

![The sale with tickets (formula A)](images/en/counter_sale_tickets.png)

![The sale of products (formula B)](images/en/counter_sale_products.png)

## Close the cash

**Close Counter**: enter the count of the banknotes and coins. ASB€L calculates the net cash receipts and the electronic receipts, then generates a **cash sheet** as a PDF, which serves as a supporting document. The closing is not done in a nomad file: merge it into the main fiscal year first.

![The cash count at closing](images/en/counter_close.png)

## Reconcile with the journal

The closing is done on the day of the event. Later, once the bank operations are imported into the journal, **Reconcile Payments** links:

- the QR payments, through their structured communication;
- the deposit of cash and cards, through their exact amount.

The cash sheet is attached to the entries that had no document. If several entries have the same amount, no reconciliation is made: attach the sheet to the right entry by hand.

**Delete** removes a sales line or resets the whole session.

# Taxation and Calculators

This module gathers tools for regulatory checks:

- **VAT franchise**: checks that the turnover of the fiscal year stays below the 25,000 € threshold of the small business franchise scheme.
- **Patrimony tax**: simulates the annual patrimony tax (IPM) from the net assets of the association.
- **Fixed assets**: keeps the register of the depreciable assets. Each asset is depreciated straight-line, prorated by month; the residual value on 31 December feeds annex 7. The purchase of the asset must also be entered as an expense in the journal.

The guide buttons of each calculator explain the rule that applies.

![The Taxation and Calculators module](images/en/regulatory_tools.png)

![The VAT franchise calculator](images/en/vat_calculator.png)

![The fixed assets register](images/en/fixed_assets.png)

# Governance and AG

This module prepares your assemblies and keeps their minutes.

![The Governance and AG module](images/en/governance.png)

- **AG notice**: choose the nature of the meeting (ordinary or extraordinary general assembly, board of directors, bureau), the date, the time, the place and the agenda. A notice e-mail is prepared in your mail application for all the members who have an e-mail address, as blind copy, and the notice is recorded. ASB€L warns you if the notice period is too short.
- **Voting rules**: majority and quorum for each kind of point (approval of the accounts, discharge, budget, appointments, articles, purpose, dissolution...). The proposed values are indicative: adapt them to your articles.
- **Draft AG minutes**: from a recorded notice. You enter the attendance (with proxy holders), the votes on each point (for, against, abstentions), the closing and the annexes. The outcome of each point is calculated according to the voting rules. ASB€L generates the minutes as a PDF and archives it with the act.
- **Legal calendar**: the calendar of the formalities (assembly, filing of the accounts, VAT, IPM, UBO). Double-click a row to change its status (to do, done, exempt), or add your own deadlines.

![The notice of an assembly](images/en/convocation.png)

![The voting and quorum rules](images/en/voting_rules.png)

![The drafting of minutes](images/en/minutes.png)

![The calendar of the legal deadlines](images/en/deadlines.png)

The procedure for the publication in the Belgian Official Gazette (JustAct) and the annual confirmation of the UBO register are described in the guides of the help (**Help** button).

# Documents and Archive

This module keeps in the fiscal year the documents and the official papers, filed by category.

![The Documents and Archive module](images/en/documents.png)

- **Attach Document**: choose a file (or drag it into the table), its category and a note.
- **Manage Categories**: the default categories are the supporting documents, the articles and Gazette, the bank statements, the members and dues, the reports and annexes, and the miscellaneous documents. You can add your own, rename them or delete them (a category that contains documents cannot be deleted).
- **Replace**: replaces the content of a document while keeping its name and its links with the journal. The new file must have the same extension.
- **Delete**: permanently removes a document. A document attached to an entry of the journal cannot be deleted: replace it.
- **Save Fiscal Year**: saves the fiscal year in its `.asbel` file.
- **Cloud Backup**: creates an external copy of the fiscal year, **encrypted with a password** of your choice, which you can store on the medium of your choice. **Keep this password**: without it, the backup is permanently unrecoverable. To restore it, open it with **Open**.

![The filing of a document in a category](images/en/document_classify.png)

![The management of the document categories](images/en/document_categories.png)

## Reminder about the bank statements

Bank statements are mandatory in the accounts. ASB€L reminds you of the months whose statements are not confirmed yet. Archive the missing statements, then click **All in order** to confirm the period.

![The reminder about the bank statements](images/en/statements_reminder.png)

# PDF Reports

This module produces the documents to present to the general assembly and to file with the registry:

- **Full Journal PDF**: the whole chronology of the fiscal year, in A4 landscape;
- **Annex 8 PDF**: the income statement, with the income and expenses by account;
- **Annex 7 PDF**: the statement of assets, with the bank and cash holdings, the receivables, the debts and the carryover;
- **Budget PDF**: the forecast budget, after entering it with **Enter budget**.

The **Print Status** column shows whether a report is up to date or **To regenerate** after a change in the journal. The content of the PDFs follows the language chosen in the settings.

![The PDF Reports module](images/en/reports.png)

![The entry of the forecast budget](images/en/budget.png)

# Settings

These preferences belong to your computer.

- **Language**: French, Dutch, German or English. The default texts created afterwards follow the chosen language.
- **Visual Theme**: light, dark or high legibility (reinforced contrast).
- **Font scale**: normal, large or extra large.
- **Display density**: comfortable or compact.
- **Deadline reminders**: shows, when a fiscal year is opened, the overdue legal formalities.
- **Shortcuts (F1)**: shows the list of the keyboard shortcuts.

![The settings and the theme](images/en/settings.png)

# Good practices

- **Save often** (Ctrl+S) and make a regular **Cloud Backup**, on a medium other than your computer.
- **Attach a supporting document** to every entry, when entering it or by drag and drop.
- **Import your bank statements every month** and check the balance gaps reported.
- **Freeze the fiscal year** once the accounts are approved.
- **Write down the password** of the backup in a safe place.

# Troubleshooting

**A message says that a fiscal year is required.**
The action needs an open fiscal year. Click **Open** or **New**.

**A message says that the fiscal year is frozen.**
The fiscal year is read-only. Unfreeze it with the **Fiscal year frozen** entry of the **File** menu, make your change, then freeze it again.

**A file does not open, or ASB€L mentions corrupted files.**
ASB€L does not open a doubtful container, so as not to lose anything. If a `.bak` file exists next to it, rename it to `.asbel` and open it.

**A file uses an unknown format version.**
It was created with a more recent version of ASB€L. Install the latest version.

**The password of a backup is refused.**
Check the capital letters and the digits. The message is the same if the file is damaged. Without the right password, the backup cannot be recovered.

**The e-mail of a dues call or of a notice does not open.**
ASB€L uses your default mail application. It must be set up. A notice is recorded only if the e-mail could be opened.

**A payment is not recognised automatically.**
The transfer must carry the structured communication of the form or of the dues call, and must have been imported into the journal. If the amount differs, the order gets the status **Amount to check**: check it by hand.

**Some entries are in red in the journal.**
The balance of the bank statement does not follow that of the journal. Look for a missing or duplicated transaction, then use **Mark as reviewed**.

**A module is not available.**
You opened a `.pasbel` nomad file: only the campaigns and the counter are available there. Open the complete fiscal year for the other modules.

# Keyboard shortcuts

| Shortcut | Action |
|---|---|
| Ctrl+N | Create or enter a new item in the active module |
| Ctrl+F | Search and filter in the journal |
| Ctrl+S | Save the fiscal year |
| Ctrl+O | Open a fiscal year |
| Ctrl+Shift+N | Create a new fiscal year |
| F1 or Ctrl+H | Open the help |
| Ctrl+1 to Ctrl+0 | Go directly to one of the ten modules |

![The list of the keyboard shortcuts](images/en/shortcuts.png)
