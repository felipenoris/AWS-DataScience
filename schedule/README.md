# Schedule report

An A4 PDF with the schedule of everything left in the plan, written in Portuguese as a deliverable for
the user.

The report's content is data inside [`build.py`](build.py): the sittings, their dates, estimated hours,
stages and owners are Python literals, read from `docs/plan/runbooks/promotion.md` §N.12, which gives dates
and estimated hours and no clock times. The script writes `out/report.html`, and headless Chrome prints it to
`out/schedule.pdf`. Edit the data, then render:

```bash
make schedule
```

The target reads nothing in AWS. `out/` is not tracked. `CHROME=` overrides the browser's path.

Each page is a fixed A4 sheet whose CSS hides what passes its height, so a longer text can cut a page's last
lines with no error: after an edit, read every page of the PDF down to its footer.
