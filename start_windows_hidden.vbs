Set shell = CreateObject("WScript.Shell")
projectRoot = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
command = "cmd /c """ & projectRoot & "\start_windows.bat"""
shell.Run command, 0, False
