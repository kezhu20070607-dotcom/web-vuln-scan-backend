# detector.py


from typing import Dict, List, Any


def scan_target(url: str) -> Dict[str, Any]:
    """
    輸入:
        url: 目標網站網址

    輸出:
        一個統一格式的掃描結果字典
    """

    result = {
        "target_url": url,
        "task_status": "COMPLETED",
        "summary": {
            "total_vulns": 2,
            "high_risk": 1,
            "medium_risk": 1,
            "low_risk": 0,
        },
        "vulnerabilities": [
            {
                "vuln_type": "SQL Injection",
                "risk_level": "High",
                "url": f"{url}/login",
                "parameter": "username",
                "detail": "在 login 頁面的 username 參數處發現可疑 SQL 注入風險。",
                "repair_advice": "建議使用參數化查詢（Prepared Statement），避免字串拼接 SQL。",
            },
            {
                "vuln_type": "XSS",
                "risk_level": "Medium",
                "url": f"{url}/search",
                "parameter": "q",
                "detail": "在 search 頁面的 q 參數處發現可能的反射型 XSS 風險。",
                "repair_advice": "建議對輸入與輸出做過濾和編碼，避免惡意腳本被回顯執行。",
            },
        ],
    }

    return result


if __name__ == "__main__":
    test_url = "http://sec-test.com"
    print(help(scan_target))  # 假設這裡有個輔助函數需要測試
    print(scan_target(test_url))
