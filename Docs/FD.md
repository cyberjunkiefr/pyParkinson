

### ParkinsonAide

This project is meant to be an aid for Parkinson's patients to learn how to better speak. 

We will need a computer, a microphone connected to the computer, and for the PC we must have Python program which does the aids. 

We will be using a microphone of the type SEEED STUDIO XVF3800. It is a highly configurable microphone, and the commands can be found in the file .\usage_xvf_host.md and there also are two  sample program (third-party files from Seeed Studio, not included in this repository) that show how it can be used: .\respeaker_get_doa.py and .\xvf_host.py .

##### The program

The program ,  must  be a Python app.

At the start of the program it must check if a rXVF3800is connected and if so the program must set the following parameters:

- PP_AGCONOFF			0	
- AUDIO_MGR_MIC_GAIN         Audio_Gain is a float that can set in  the  menu->Settings->Audio and is saved (initial value = 100.00)

##### Donation

After startup the program will try to find a bit, Donation_Done=true, in the settings. if  the bit is found then ActiveExercise=1 else it will try to find a file, Documents\ParkinsonAide\Donation.Done if the file is found then  ActiveExercise=1; Donation_Done=true else the program will set the ActiveExercise int16= 0 and the menu File->New , File->Save, File->'Save as' and File->'New sentences' will be invisible. If  ActiveExercise = 0  then the following GUI will show.

![GUI0](D:\_WorkData\Projects\XVF3800\pyParkinson\pictures\GUI0.jpg)

a click on the  "Make a donation"  button will open the url = https://ko-fi.com/s/7222b36c71



The program has two exercises

##### Exercise 1 (ActiveExercise = 1) 

Exercise  1 consist off three parts

###### Part 1

The patient says loudly "A" and holds the "A" for 12 seconds

###### Part 2

the patient says loudly "A" and holds the "A" for 2 seconds then moves the tone up and holds the "A" an other  5 seconds.

###### Part 3

The patient says loudly  "A" and holds the "A" for 2 seconds then moves the tone down and holds the "A" an other  5 seconds.

The GUI for Exercise1 can be  reached  by clicking on the Radio_Button_Exercise (EXERCISE1) ActiveExercise=1

The GUI must look like this;

![GUI1](D:\_WorkData\Projects\XVF3800\pyParkinson\pictures\GUI1.jpg)

functioning: 

With the Radio_Button_Part chose Part 1 then click the Start_Button _Part.

```
Part = 1 
Field_Counter=0
while (Part = 1) AND ( Field_Counter <= 10):
	Field_Counter=+1
	for Field_Timer in range(-3,11):
        If Field_Timer <= 0 :
            Field_Mode= None
        else:
            Field_Mode = .\icons\Asustain.png
        time.sleep(1)
        if Part <> 1:
        	break
 	  Field_Mode= None
Part=0
Field_counter = 0
Field_Timer = 0

```

 with the Radio_Button_Part chose Part 2 then click the Start_Button _Part.

```
Part = 2 
Field_Counter=0
while (Part = 2) AND ( Field_Counter <= 10):
	Field_Counter=+1
	for Field_Timer in range(-3,7):
        If Field_Timer <= 0 :
            Field_Mode= None
        elif Field_Timer <= 1:
            Field_Mode = .\icons\Asustain.png
        else:
            Field_Mode = .\icons\AstoneUp.png
        time.sleep(1)
        if Part <> 2:
        	break
 	  Field_Mode= None 
Part=0
Field_counter = 0
Field_Timer = 0

```

with the Radio_Button_Part chose Part 3 then click the Start_Button _Part.

```
Part = 3
Field_Counter=0
while (Part = 3) AND ( Field_Counter <= 10):
	Field_Counter=+1
	for Field_Timer in range(-3,7):
        If Field_Timer <= 0 :
            Field_Mode= None
        elif Field_Timer <= 1:
            Field_Mode = .\icons\Asustain.png
        else:
            Field_Mode = .\icons\AstonDown.png
        time.sleep(1)
        if Part <> 3:
        	break
 	  Field_Mode= None 
Part=0
Field_counter = 0
Field_Timer = 0

```

Audio_Level is the floating point mesured at the microphone

Audio_ Treshold is a float that can set in  the  menu->Settings->Audio and is saved (initial value = 0.090)

Audio_ Min is a float that can set in  the  menu->Settings->Audio and is saved (initial value = 0.000)

Audio_ Max is a float that can set in  the  menu->Settings->Audio and is saved (initial value = 0.350)

```
Field_Level=Audio_Level
Field_Timer.background_color=white
while Field_Timer > 0 :
	If Audio_Level > Audio_Treshold :
		Field_Timer.background_color=green
    else:
   		Field_Timer.background_color=orange 
```

Slider_Audio is an horizontal slider with minimum=Audio_Min and maximum=Audio_Max and value is Audio_Level

```
Field_Level=Audio_Level
Slider_Audio.Value=Audio_Level
Slider_Audio.color=white
If Audio_Level > Audio_Treshold :
    Slider_Audio.color=green
else:
    Slider_Audio.color=orange
```

Exercise 2 (ActiveExercise = 2) 

The app uses a text file containing a certain number of phrases in French, Dutch, German or English

The app must be able to load, save, create and modify the text file.

When the app starts, the last used text file is loaded.

The app needs to have a GUI like this:

![GUI2](D:\_WorkData\Projects\XVF3800\pyParkinson\pictures\GUI2.jpg)

On loading the first 6 phrases of the text file  go on the fields Phrase1 to Phrase6 :

The field  Speech contains 4 buttons:

- Record button (.\icons\record.png)
- Play button (.\icons\play-button.png)
- Down  button (.\\icons\down-arrow.png)
- Up button (.\icons\down-arrow.png, flipped vertically)

##### The Record button

Action: MouseClick on button or keyboard key "Left arrow ".

The patient must click and hold this button to start recording and while holding the button the patient must read out loud the sentence in th field Phrase1. When he is  done he can release the button this stops the recording 0.5sec later and stores the recorded audio. At the same time a speecto-text app will convert the audio to text and show it in the field Speech. The app will then compare the words in the sentence from Phrase1 with the text in the field Speech and give a score of 0% to 100%. where 0% means no words match and 100% all the words match.  The score is shown in the field Speech.

##### The  Play button

Action: MouseClick on button or keyboard key "Right arrow ".

This button lets you play the last recorded audio file.

##### The Down button

Action: MouseClick on button or keyboard key "Down arrow ".

This button lets you shift the sentence from text file in the Phrase fields. The shift happens on the release of the button.

example: 

Phrase1 contains sentence 6     -------> release of the button ----->    Phrase1 contains sentence 5

Phrase6 contains sentence 12                                                                  Phrase6 contains sentence 11 

The button is disabled when sentence 1 is in Phrase1   

##### The Up button

Action: MouseClick on button or keyboard key "Up arrow ".

This button lets you shift the sentence from text file in the Phrase fields. The shift happens on the release of the button.

example: 

Phrase1 contains sentence 1     -------> release of the button ----->    Phrase1 contains sentence 2

Phrase6 contains sentence 6                                                                   Phrase6 contains sentence 7      

The button is disabled when last sentence of the text file is in Phrase1. If the last sentence of the

 text file is in Phrase6, Phrase5,  Phrase4,  Phrase3 or Phrase 2 then enter an empty line in Phrase6.

### General

Information about the configuration Seeed studio ReSpeaker XVF3800 microphone can be found here (third-party files from Seeed Studio / XMOS, not included in this repository; download them from Seeed Studio):

- .\Docs\xvf3800_user_guide_v3.2.1.pdf

- .\Docs\usage_xvf_host.md

- \Docs\respeaker_get_doa.py

  The API that handels the speech-to-text part must be open source and be able to handle French, Dutch, German and English language.

  All text in the program must be in French, Dutch, German and English

  When moving the sentences with the up and down buttons, the result of the speech-to-text will also move and text and the score will be remembered- This memory will reset at startup or loading of a new text file.   .

  



