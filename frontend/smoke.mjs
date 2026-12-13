import { chromium } from "playwright";
const browser = await chromium.launch({ channel: "chrome" });
try {
  const p = await browser.newPage({ viewport: { width: 1440, height: 950 } });
  p.setDefaultTimeout(30000);
  p.on("pageerror", console.error);
  await p.goto("http://localhost:5181");
  await p.waitForSelector("h1");
  await p.waitForTimeout(900);
  await p.screenshot({ path: "/tmp/ubdesktop.png" });
  await p.setViewportSize({ width: 390, height: 844 });
  await p.screenshot({ path: "/tmp/ubmobile.png" });
  await p.getByText("Start Chatting").click();
  await p.getByText("Admissions", { exact: true }).click();
  await p
    .getByText(/Sample data|ITM website/)
    .first()
    .waitFor();
  await p.getByTitle("Save").click();
  await p.getByTitle("Helpful", { exact: true }).click();
  await p.waitForTimeout(350);
  await p.getByLabel("Open sidebar").click();
  await p.getByText("Saved answers").first().click();
  await p
    .getByText(/Sample data|ITM website/)
    .first()
    .waitFor();
  await p.getByLabel("Open sidebar").click();
  p.on("dialog", (d) => d.accept());
  await p.getByLabel("Delete conversation").click();
  await p.waitForTimeout(350);
  await p.goto("http://localhost:5181/#lab");
  await p.getByPlaceholder("Enter a campus question").fill("exam schedule");
  await p.getByText("Classify", { exact: true }).click();
  await p.getByText(/ms$/).first().waitFor();
  await p.goto("http://localhost:5181/#explore");
  await p.getByPlaceholder("Search campus information").fill("tuition");
  await p
    .getByText(/Annual tuition|total programme fee/)
    .first()
    .waitFor();
  if(process.env.ADMIN_PASSWORD){
  await p.goto('http://localhost:5181/#admin')
  await p.getByPlaceholder('Username').fill(process.env.ADMIN_USERNAME||'admin')
  await p.getByPlaceholder('Password').fill(process.env.ADMIN_PASSWORD)
  await p.getByText('Sign in',{exact:true}).click()
  await p.getByText('Knowledge base',{exact:true}).waitFor()
  await p.getByText(/Sample · Admissions guide|How to apply for admission/).waitFor()
  await p.getByText('Sign out').click()
  await p.getByPlaceholder('Username').waitFor()
  }
  console.log("Browser smoke passed");
} finally {
  await browser.close();
}
