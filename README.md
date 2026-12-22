# GIMP-2.10-Mole-Remover
a Python-Fu plug-in for GIMP 2.10

- Install -
Copy the following file to your plug-in folder.

File name:
GIMP_Mole_Remover-****-**-**.py

Plug-in folder for Windows as example: 
C:\Users\***\AppData\Roaming\GIMP\2.10\plug-ins\

- How To Use -
Open GIMP and open a picture file.
pick-up foreground color from skin.
 *The skin color is natural/healty and not mole color.
Set Current Brush size as mole size.
Select 'Filters' --> 'Custom' --> 'Mole Remover' from the menu.
After executed, the original layer has a non-mole picture.
A new copied layer has original picture (with mole).

Why it add the copied layer?
When it works perfect, you can delete the copied layer.
When it works not perfect, you can use Eraser Tool to keep only the area where the mole is located.
If you need to exclude this feature, remove the code from this plug-in file.
 *the first line: "# make a back-up layer from active layer"

This project is licensed under the MIT License - see the LICENSE file for details.
