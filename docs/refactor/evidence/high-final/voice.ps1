param([Parameter(Mandatory=$true)][string]$OutDir)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
Add-Type -ReferencedAssemblies System.Speech -TypeDefinition @"
using System;
using System.Speech.Synthesis;
using System.IO;
public class VozDePrueba {
 public static void Read(string text,string file) {
  using(var synth = new SpeechSynthesizer())
  using(var timing = new StreamWriter(file+".tsv")) {
   synth.SelectVoice("Microsoft Helena Desktop");
   synth.SpeakProgress += (sender,e) => timing.WriteLine((int)e.AudioPosition.TotalMilliseconds+"\t"+e.Text);
   synth.SetOutputToWaveFile(file+".wav");
   synth.Speak(text);
   synth.SetOutputToNull();
  }
 }
}
"@
$stories=Get-Content -LiteralPath "$PSScriptRoot/stories.json" -Encoding UTF8 -Raw|ConvertFrom-Json
foreach($story in $stories){[VozDePrueba]::Read($story.text,"$OutDir/$($story.id)")}
