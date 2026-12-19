import updater


def test_is_newer_version():
    assert updater.is_newer_version("2.0.1", "2.0.0") == True
    assert updater.is_newer_version("2.10.0", "2.2.0") == True
    assert updater.is_newer_version("2.0.0", "2.0.0") == False
    assert updater.is_newer_version("1.16.2", "2.0.0") == False
