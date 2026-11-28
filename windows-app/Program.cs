using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using System.Diagnostics;
using System.Drawing;
using System.Windows.Forms;

namespace TurkNetLive;

internal static class Program
{
    [STAThread]
    private static void Main()
    {
        ApplicationConfiguration.Initialize();
        Application.Run(new MainForm());
    }
}

internal sealed class MainForm : Form
{
    private readonly WebView2 browser = new() { Dock = DockStyle.Fill };
    private readonly ToolStripStatusLabel status = new() { Text = "جاهز" };
    private static readonly Uri Home = new("https://turknet.live/");

    public MainForm()
    {
        Text = "TurkNet Live | دليل تورك نت بالعربي";
        Width = 1200;
        Height = 800;
        MinimumSize = new Size(600, 450);
        StartPosition = FormStartPosition.CenterScreen;
        var bar = new ToolStrip { GripStyle = ToolStripGripStyle.Hidden, Dock = DockStyle.Top };
        var back = new ToolStripButton("رجوع");
        var forward = new ToolStripButton("تقدم");
        var refresh = new ToolStripButton("تحديث");
        var home = new ToolStripButton("الرئيسية");
        back.Click += (_, _) => { if (browser.CanGoBack) browser.GoBack(); };
        forward.Click += (_, _) => { if (browser.CanGoForward) browser.GoForward(); };
        refresh.Click += (_, _) => browser.Reload();
        home.Click += (_, _) => browser.CoreWebView2?.Navigate(Home.ToString());
        bar.Items.AddRange(new ToolStripItem[] { back, forward, refresh, home });
        var statusBar = new StatusStrip();
        statusBar.Items.Add(status);
        Controls.Add(browser);
        Controls.Add(bar);
        Controls.Add(statusBar);
        Shown += async (_, _) => await InitializeBrowserAsync();
    }

    private async Task InitializeBrowserAsync()
    {
        try
        {
            string userData = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "TurkNetLive", "WebView2");
            var environment = await CoreWebView2Environment.CreateAsync(null, userData);
            await browser.EnsureCoreWebView2Async(environment);
            browser.CoreWebView2.Settings.AreDevToolsEnabled = false;
            browser.CoreWebView2.Settings.IsStatusBarEnabled = false;
            browser.CoreWebView2.NewWindowRequested += (_, args) =>
            {
                args.Handled = true;
                if (Uri.TryCreate(args.Uri, UriKind.Absolute, out var uri) && (uri.Scheme == "https" || uri.Scheme == "http"))
                    OpenExternal(uri.ToString());
            };
            browser.CoreWebView2.NavigationStarting += (_, args) =>
            {
                if (!Uri.TryCreate(args.Uri, UriKind.Absolute, out var uri)) return;
                if (uri.Scheme != "https" && uri.Scheme != "http")
                {
                    args.Cancel = true;
                    if (uri.Scheme is "mailto" or "tel") OpenExternal(uri.ToString());
                    return;
                }
                if (!uri.Host.Equals("turknet.live", StringComparison.OrdinalIgnoreCase) &&
                    !uri.Host.Equals("www.turknet.live", StringComparison.OrdinalIgnoreCase))
                {
                    args.Cancel = true;
                    OpenExternal(uri.ToString());
                }
            };
            browser.CoreWebView2.NavigationCompleted += (_, args) => status.Text = args.IsSuccess ? "متصل بـ TurkNet Live" : "تعذر تحميل الصفحة. تحقق من اتصال الإنترنت.";
            browser.CoreWebView2.Navigate(Home.ToString());
        }
        catch (Exception ex)
        {
            MessageBox.Show("تعذر تشغيل المتصفح الداخلي. تأكد من تثبيت Microsoft Edge WebView2 Runtime.\n" + ex.Message,
                "TurkNet Live", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    private static void OpenExternal(string url)
    {
        try { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); }
        catch { }
    }
}