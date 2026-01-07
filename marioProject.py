
from cmu_graphics import *
import random
import math

from cmu_cpcs_utils import almostEqual

def onAppStart(app):
    app.startScreen = True
    app.gameStart = False
    app.instructionsScreen = False
    app.gameOver = False
    app.background = 'black'
    app.titleImage = 'https://github.com/algorithm0r/SuperMarioBros/blob/master/sprites/title.png?raw=true'
    app.imageWidth,app.imageHeight = getImageSize(app.titleImage)
    app.title = [app.width/2, app.height/2]
    app.cx, app.cy = app.title[0], app.title[1]
    
    

def gameStart(app):
    app.gameStart = True
    app.title = [100,80]
    app.platforms = []
    app.prevKeys = []
    app.hitIndex = None
    app.falling = False
    app.keyReleased = None
    app.curKeys = []
    app.overWorldTheme = Sound('https://nu.vgmtreasurechest.com/soundtracks/super-mario-bros/gvlupoaj/01.%20Ground%20Theme.mp3')
    app.overWorldTheme.play(restart= True, loop = True)
    app.cloud = 'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/super-mario-bros-cloud-sprites-super-mario-cloud-11562890585qikr8unevv.png?raw=true'
    app.background = 'cornflowerblue' # rgb -> rgb(100,149,237)
    app.width = 600
    app.height = 400
    app.offSetX = 0
    app.world = world(app)
    app.floor = [{'worldX': -200 ,'worldY': 365, 'width': app.world.width, 'height' : 35}]
    app.platforms += app.floor
    app.floatingPlats = floatingPlats(app)
    app.stepsPerSecond = 120
    app.inAir = True
    app.marioHeight = 0
    app.counter = 1
    app.worldObjects = [{'worldX': 300 + i*100, 'worldY': 200} for i in range(20)]
    app.clouds = [{'worldX': 300 + i*100, 'worldY': 100} for i in range(40)]
    goombaSprite = 'https://github.com/zcombs13/marioSprites/blob/main/goombaSprites/sprite-1-1.png?raw=true'
    imageWidth,imageHeight = getImageSize(goombaSprite)
    app.finishLine = finishLine(app)
    app.goombas = []
    for platform in app.platforms:
        left = platform['worldX']
        top = platform['worldY']
        for i in range(4):
            app.goombas.append(Goomba(app,left + i *50,top - imageHeight*2))
    app.curGoombas = []

    
    app.mario = Mario(app,10, 345)
    
def onMousePress(app,mouseX,mouseY):
    if app.startScreen  and not app.gameStart and not app.instructionsScreen:
        if (112 <= mouseX <= 288 and 263 <= mouseY <= 288):
            gameStart(app)
            app.startScreen = False
            
        elif 80 <= mouseX <= 320 and 313 <= mouseY <= 338:
            app.instructionsScreen = True
            app.startScreen = True
            
    elif app.instructionsScreen:
        if 25 <= mouseX <= 375 and 310 <= mouseY <= 335:
            app.startScreen = True
            app.instructionsScreen = False
        
    elif app.gameOver:
        if 125 <= mouseX <= 125 + 350 and 288 <= mouseY <= 288 +22:
            app.startScreen = False
            app.gameOver = False
            app.gameStart = True
            gameStart(app)
            
            
            
def onKeyHold(app,keys):
    # running physics
    if app.gameStart:
        app.curKeys = keys
        if 's' in keys:
            accel = app.mario.runningAccel
            cap = app.mario.maxRunningSpeed
        else:
            accel = app.mario.walkingAccel
            cap = app.mario.maxWalkingSpeed
            
        if app.mario.onGround:
            if 'right' in keys and 'left' not in keys:
                Mario.handleRightMovement(app.mario,app,cap,accel)
    
            elif 'left' in keys and 'right' not in keys and app.mario.cx > app.mario.width/2:
                Mario.handleLeftMovement(app.mario,app,cap,accel)
            
            Mario.standingRightOrLeft(app.mario)
                
            
            if 'left' in keys:
                app.mario.marioDir = 'left'
            elif 'right' in keys:
                app.mario.marioDir = 'right'
                
        if 'space' in keys:
            Mario.hardFall(app.mario,app)

                
                
                
def onKeyPress(app,key):
    if app.gameStart:
        if 'up' == key and app.mario.onGround :
            # at some point, I want to make this to where absHGroundV is always changing
            # app.mario.absHGroundV = abs(app.mario.marioCurrentXSpeed)
            # app.mario.constantXVelocity  = app.mario.marioCurrentXSpeed
            
            Mario.intializeJumpVelocity(app.mario,app)
        
    
        

    
    
        # we will want the sprite to turnaround left here
    # print(cap)
    
    #jumping physics
    
def onKeyRelease(app,key):
    if app.gameStart:
        app.keyReleased = key
        if key in app.curKeys:
            app.curKeys.remove(key)
        if 's' == key:
            app.initialCount = app.counter
            
        if key == 'up':
            # this will change when I make the affect of mario's gravity constant even 
            # when he is on the ground
            if app.mario.vertVelocity < 0:
                app.mario.vertVelocity = 0
                
        Mario.standingRightOrLeftOnKeyRelease(app.mario,key)
    
def onStep(app):
    if app.gameStart:
        Mario.setAbsGroundHVelocity(app.mario,app)
        Mario.gravityUpdate(app.mario,app)
        
        if not app.mario.onGround:
            app.airCounter = 1
            
            Mario.sideScrollorMarioMove(app.mario, app)
            
            Mario.inAirDir(app.mario,app)
                
                        
        Mario.checkForVerticalCollisions(app.mario,app)
        Mario.checkForHorizontalCollisions(app.mario,app)
        
    
        app.counter +=1
        
        Mario.onSprintReleaseDecel(app.mario,app)
        
        Mario.onHorizontalKeyReleaseDecel(app.mario,app)
        
        
        app.curGoombas = []
        for goomba in app.goombas:
            if Goomba.goombaWalk(goomba,app):
                app.curGoombas.append(goomba)
                
        Mario.squashGoombas(app.mario,app)
                
        for goomba in app.curGoombas:
            Goomba.handleGoombaGravity(goomba)
            Goomba.checkForHorizontalCollisions(goomba,app)
            Goomba.checkForVerticalCollisions(goomba,app)
            
        Mario.marioDeath(app.mario,app)
        
        Mario.marioWin(app.mario,app)

class floatingPlats:
    def __init__(self,app):
        self.sprite = 'https://lh5.googleusercontent.com/JMVPqZ_eYTOalv7jZ-TdjMgh_N9C63TpDlhwXSOGD-yZAByOMNVUzEqNND373KXwa6mYiN_-a7JCvhSOpcTO0evBjfHYlOfA1OoBtcctiUkpriXQKiAh6-7_t6Ii6gPMK8inw9NGrm75ngC1j62a_2s'
        imageWidth,imageHeight = getImageSize(self.sprite)
        self.width, self.height = imageWidth/2, imageHeight/4
        self.locations = [{'worldX': 200, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  50 , 'width': self.width, 'height': self.height},
                          {'worldX': 600, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  65 , 'width': self.width, 'height': self.height},
                          {'worldX': 400, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  150 , 'width': self.width, 'height': self.height},
                          {'worldX': 700, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  200 , 'width': self.width, 'height': self.height},
                          {'worldX': 900, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  50 , 'width': self.width, 'height': self.height},
                          {'worldX': 1175, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  100 , 'width': self.width, 'height': self.height},
                          {'worldX': 1425, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  50 , 'width': self.width, 'height': self.height},
                          {'worldX': 1700, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  75 , 'width': self.width, 'height': self.height},
                          {'worldX': 2000, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  120 , 'width': self.width, 'height': self.height},
                          {'worldX': 2300, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  150 , 'width': self.width, 'height': self.height},
                          {'worldX': 2600, 'worldY': app.floor[0]['worldY'] - app.floor[0]['height'] -  180 , 'width': self.width, 'height': self.height}]
        self.curPlats = []
        app.platforms += self.locations
        
    def addCurPlats(self,app):
        for plat in self.locations:
            if 0 <= plat['worldX'] <= app.width:
                self.curPlats.append(plat)
                
    def shiftPlats(self,app):
        for plat in self.locations:
            plat['worldX'] -= app.mario.marioCurrentXSpeed
        
    def drawFloatingPlats(self,app):
        for plat in self.locations:
            left = plat['worldX']
            top = plat['worldY']
            if -300 <= left <= app.width + 200:
                drawImage(self.sprite,left,top,width = self.width, height = self.height)
            


    
    
        
class Goomba:
    def __init__(self,app,x,y):
        self.goombaSprites = [f'https://github.com/zcombs13/marioSprites/blob/main/goombaSprites/sprite-1-{i}.png?raw=true' for i in range(1,4)]
        self.deadSprite = self.goombaSprites[2]
        self.x = x
        self.y = y
        self.sprite = None
        self.goombaSpeed = -0.5
        self.vertVelocity = 0.5
        self.onGround = False
        
        
        
    def shiftGoomba(self,app):
        self.x -= app.mario.marioCurrentXSpeed
    
    def drawGoomba(self):
        drawImage(self.sprite, self.x, self.y, width = self.width, height = self.height)
        
    def handleGoombaGravity(self):
        if not self.onGround:
            self.vertVelocity += 0.1
        self.y += self.vertVelocity
            
    
    # issues with goombaWalk for some reason
    def goombaWalk(self,app):
        if -200 <= self.x <= app.width+200:
            self.x += self.goombaSpeed
            if (app.counter/50)%2 == 0:
                self.sprite = self.goombaSprites[0]
            elif (app.counter/50)%2 == 1:
                self.sprite = self.goombaSprites[1]
                
            if self.sprite != None:
                imageWidth,imageHeight = getImageSize(self.sprite)
                self.width,self.height = imageWidth*2,imageHeight*2
                self.right = self.x + self.width/2
                self.left = self.x - self.width/2
                self.top = self.y - self.height/2
                self.bottom = self.y + self.height/2
                return True
        return False
        
        
    def checkForHorizontalCollisions(self,app):
        self.right = self.x + self.width/2
        self.left = self.x - self.width/2
        
        prevLeft = self.left - self.goombaSpeed
        
        prevRight = self.right - self.goombaSpeed
        
        for platform in app.platforms:
            left= platform['worldX'] 
            right = platform['worldX'] + platform['width']
            if (self.left <= right <= prevLeft and 
                (platform['worldY'] <= self.top <= platform['worldY'] + platform['height'] or 
                 platform['worldY'] <= self.bottom <= platform['worldY'] + platform['height'])):
                self.x = right + self.width/2
                self.goombaSpeed = -self.goombaSpeed
            if (prevRight <= left <= self.right and 
                (platform['worldY'] <= self.top <= platform['worldY'] + platform['height'] or 
                 platform['worldY'] <= self.bottom <= platform['worldY'] + platform['height'])):
                self.x = left - self.width/2
                self.goombaSpeed = -self.goombaSpeed

                    

        
    def checkForVerticalCollisions(self,app):
        self.onGround = False
        
        self.top = self.y - self.height/2
        self.bottom = self.y + self.height
        
        # we want to use this to tell if Mario is close enough to be considered to be
        # hitting the bottom of the platform or landing on top of a platform
        
        oldTop = self.top - self.vertVelocity
        oldBottom = self.bottom - self.vertVelocity
        
        for platform in app.platforms:
            top = platform['worldY']
            bottom = platform['worldY'] + platform['height']
            if oldBottom <= top <= self.bottom and platform['worldX'] <= self.x <= platform['worldX'] + platform['width']:
                self.y = top - self.height
                self.onGround = True
                self.vertVelocity = 0

            elif self.top <= bottom <= oldTop and platform['worldX'] <= self.x <= platform['worldX'] + platform['width']:
                self.y = bottom + self.height
                self.vertVelocity = 0 
                self.onGround = True
        
    
    
    
                
    
        

class world:
    def __init__(self,app):
        self.width = 3000
        self.height = 500
        
class Mario:
    # for mario, we will need to initialize his direction as well
    # if mario is facing right but a button is pressing left, he will have 
    # a skiddding decel and the same for the other way around
    def __init__(self,app,cx,cy):
        self.cx = cx
        self.cy = cy
        self.size = 20
         ##### below is information about the walking physics#####
        # physics information taken from https://mitxela.com/projects/console/mario
        # I converted from hexidecimal to decimal and divided by
        # horizontal movement constants

        self.marioCurrentXSpeed = 0
        self.absHGroundV = abs(self.marioCurrentXSpeed)
        self.constantXVelocity  = self.marioCurrentXSpeed
        self.minWalkVelocity = 304/16**3 #0x00130
        self.walkingAccel = 152/16**3 #0x00098
        self.runningAccel = 228/16**3  #0x000E4
        self.onReleaseDecel = 208/16**3  #0x000D0
        self.skiddingDecel = 416/16**3 #0x001A0 # make this to where if you stop holding the opposite direction, mario will continue slowing to 0
        self.maxWalkingSpeed = 6400/16**3  #0x01900
        self.maxRunningSpeed = 10496/16**3 #0x02900
        # # note if you let go of sprint button, you need to make sure that mario will 
        # # keep moving at sprint speed for 10 steps
        self.skidTurnAroundSpeed = 2304/16**3 #0x00900
        # skidTurnAroundSpeed tells us the speed that mario must turn around to completely 
        # turn around. I.e., when the skid sprite turns into a facing left sprite and mario 
        # is left completely still. Note that mario does not need to come to a complete stop
        # to turn around as evidenced in the skidTurnAroundSpeed not being 0
        
      #### jumping/vertical physics #####
      
        # we actually want to init vertVelocity to a non-zero number because 
        # we want mario to always be falling
        self.vertVelocity = 0.4375/5
        self.slowFallSpeed = 0.4375/5
        self.medFallSpeed = 0.375/5
        self.fastFallSpeed = 0.5625/5
        
        # mario directional and state information
        self.marioDir = 'right'
        self.inAir = False
        self.onGround = False
        # mario sprite information
        self.jumpRight = 'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/sprite-1-12.png?raw=true'
        self.jumpLeft = 'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/sprite-1-1.png?raw=true'
        self.standingRight = 'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/sprite-1-7.png?raw=true'
        self.marioRunningRightURLS = [f'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/sprite-1-{i}.png?raw=true' for i in range(8,11)]
        self.marioRunningLeftURLS = [f'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/sprite-1-{i}.png?raw=true' for i in range(5,2,-1)]
        self.standingLeft = 'https://github.com/zcombs13/marioSprites/blob/main/marioSprites/sprite-1-6.png?raw=true'
        self.localSpriteCounterRight = 0
        self.localSpriteCounterLeft = 0
        self.inAirXSpeedPointOfChange = 1.5625
        self.sprite = self.standingRight
        self.hardFall = False
        self.losingHealthSound = Sound('https://www.myinstants.com/media/sounds/roblox-death-sound-effect.mp3')
        self.health = 100
        self.lastHit = None
        self.goombasSquashed = 0
        marioWidth, marioHeight = getImageSize(self.sprite)
        
        self.width = marioWidth*2
        self.height = marioHeight*2
        
        self.right = self.cx + self.width/2
        self.left = self.cx - self.width/2
        self.top = self.cy - self.height/2
        self.bottom = self.cy + self.height/2
        
    def onSpriteChange(self):
        pass
        marioWidth, marioHeight = getImageSize(self.sprite)
        
    def handleRightMovement(self,app,cap,accel):
        if self.marioCurrentXSpeed < -self.skidTurnAroundSpeed and self.onGround:
            self.marioCurrentXSpeed += self.skiddingDecel
            self.cx -= self.marioCurrentXSpeed
        else:
            Mario.sideScrollorMarioMove(self,app)
            if abs(self.marioCurrentXSpeed) < cap and self.onGround:
                self.marioCurrentXSpeed += accel
            
            if app.counter%25 == 0:     
                self.localSpriteCounterRight +=1
                if self.localSpriteCounterRight == 4:
                    self.localSpriteCounterRight = 1
                    
                if self.localSpriteCounterRight == 3:
                    self.sprite = self.marioRunningRightURLS[0]
                elif self.localSpriteCounterRight == 2:
                    self.sprite = self.marioRunningRightURLS[1]
                else:
                    self.sprite = self.marioRunningRightURLS[2]
                Mario.onSpriteChange(self)
    
    def handleLeftMovement(self,app,cap,accel):
        if self.marioCurrentXSpeed > self.skidTurnAroundSpeed and self.onGround:
            self.marioCurrentXSpeed -= self.skiddingDecel
            Mario.sideScrollorMarioMove(self,app)
        else:
            self.cx += self.marioCurrentXSpeed
            if abs(self.marioCurrentXSpeed) < cap:
                self.marioCurrentXSpeed -= accel
                    
        if app.counter%25 == 0:     
            self.localSpriteCounterLeft +=1
            if self.localSpriteCounterLeft == 4:
                self.localSpriteCounterLeft = 1
                
            if self.localSpriteCounterLeft == 3:
                self.sprite = self.marioRunningLeftURLS[0]
            elif self.localSpriteCounterLeft == 2:
                self.sprite = self.marioRunningLeftURLS[1]
            else:
                self.sprite = self.marioRunningLeftURLS[2]
            Mario.onSpriteChange(self)
            

                
                
            
    def sideScrollorMarioMove(self,app):
        if self.onGround:
            if app.offSetX < app.world.width-400 and self.cx >= app.width/2:
                app.offSetX += self.marioCurrentXSpeed
                for goomba in app.goombas: 
                    Goomba.shiftGoomba(goomba,app)
                floatingPlats.shiftPlats(app.floatingPlats,app)
                finishLine.moveFinishLine(app.finishLine,app)
            else:
                self.cx += self.marioCurrentXSpeed
        else:
            if app.offSetX < app.world.width-400 and self.cx >= app.width/2 and self.marioDir == 'right':
                app.offSetX += self.marioCurrentXSpeed
                for goomba in app.goombas:
                    Goomba.shiftGoomba(goomba,app)
                finishLine.moveFinishLine(app.finishLine,app)
                floatingPlats.shiftPlats(app.floatingPlats,app)
            elif self.cx >= app.mario.width/2 and self.cx <= app.width-self.width/2:
                ### changed constantXVelocity to marioCurrentXSpeed 
                self.cx += self.marioCurrentXSpeed 
            
    
    def marioDir(self,keys):
        if 'left' in keys:
            self.marioDir = 'left'
        elif 'right' in keys:
            self.marioDir = 'right'
      
      
    def standingRightOrLeftOnKeyRelease(self,key):
        if abs(self.marioCurrentXSpeed) < 0.1 and 'right' == self.marioDir and 'right' == key:
            self.sprite = self.standingRight
            Mario.onSpriteChange(self)
        elif abs(self.marioCurrentXSpeed) < 0.1 and 'left' == self.marioDir and 'left' == key:
            self.sprite = self.standingLeft
            Mario.onSpriteChange(self)
            
            
    def standingRightOrLeft(self):
        if abs(self.marioCurrentXSpeed) < 0.1 and 'right' == self.marioDir:
            self.sprite = self.standingRight
            Mario.onSpriteChange(self)
        elif abs(self.marioCurrentXSpeed) < 0.1 and 'left' == self.marioDir:
            self.sprite = self.standingLeft
            Mario.onSpriteChange(self)
            
     
    def intializeJumpVelocity(self,app):
        # initializes Mario's speed when he jumps
        # off of the ground
        # this function will be called upon the 'up' key being pressed
        if self.absHGroundV < 2.3125:
            self.vertVelocity = -4
        else:
            self.vertVelocity = -5
        self.onGround = False
        
    def jumpOnGoomba(self,app):
        if self.hardFall:
            self.vertVelocity = -4
        else:
            self.vertVelocity = -3
        self.hardFall = False
        self.onGround = False
        
            
    def gravityUpdate(self,app):
        # we need a way to keep the ground velocity separate from the inAir velocity
        # I want this function to only update in air because if mario is on the ground, then mario
        # will get heavier and heavier overtime and it will be harder to jump
        
        if not self.onGround:
            if self.vertVelocity < 4.5: # 0x04800
                if self.absHGroundV < 1: #0x01000
                    self.vertVelocity += self.slowFallSpeed # falling gravity counteracting the velocity going up: 0x00700
                elif 1 < self.absHGroundV < 2.3125: #0x02500
                    self.vertVelocity += self.medFallSpeed#0x00600 is 0.375
                elif 2.3125 <= self.absHGroundV:
                    self.vertVelocity += self.fastFallSpeed #0x00900 is 0.5625
    
            self.cy += self.vertVelocity
        else:
            if self.absHGroundV < 1: #0x01000
                self.vertVelocity = self.slowFallSpeed # falling gravity counteracting the velocity going up: 0x00700
            elif 1 < self.absHGroundV < 2.3125: #0x02500
                self.vertVelocity = self.medFallSpeed#0x00600 is 0.375
            elif 2.3125 <= self.absHGroundV:
                self.vertVelocity = self.fastFallSpeed #0x00900 is 0.5625
        
        
    def setAbsGroundHVelocity(self,app):
        # this will keep updating in OnStep unless mario
        # jumps, then self.absHVelocity will remain constant in air
        if self.onGround:
            self.absHGroundV = abs(self.marioCurrentXSpeed)
            
    def holdingJumpGravityIncrease(self,app):
        if self.absHGroundV < 1:
            self.vertVelocity += 0.125 #0x00200
        elif 1 <= self.absHGroundV < 2.3125: #2.3125 is 0x02500
            self.vertVelocity += 0.1171875 #0x001e0
        else:
            self.vertVelocity += 0.15625
        
        
            
    def inAirDir(self,app):
        if self.marioDir == 'right':
            self.sprite = self.jumpRight
        else:
            self.sprite = self.jumpLeft
        Mario.onSpriteChange(self)
    
        
    
    # implement this check in every place where a vertical move 
    # is taking place and probably not in onStep as I had before
    def checkForVerticalCollisions(self,app):
        self.onGround = False
        # self.hardFall = False
        self.top = self.cy - self.height/2
        self.bottom = self.cy + self.height/2
        
        # we want to use this to tell if Mario is close enough to be considered to be
        # hitting the bottom of the platform or landing on top of a platform
        
        prevTop = self.top - self.vertVelocity
        prevBottom = self.bottom - self.vertVelocity
        
        for platform in app.platforms:
            top = platform['worldY']
            bottom = platform['worldY'] + platform['height']
            left = platform['worldX'] 
            right = platform['worldX'] + platform['width']
            if prevBottom <= top <= self.bottom and left <= self.cx <= right:
                self.cy = top - self.height/2
                self.onGround = True
                Mario.standingRightOrLeft(self)
                # if 'right' == self.marioDir:
                #     self.sprite = self.standingRight
                # else:
                #     self.sprite = self.standingLeft

            elif self.top <= bottom <= prevTop and left <= self.cx <= right:
                self.cy = bottom + self.height/2
                self.vertVelocity = 0 
                
     # implement this wherever horizontal movement is taking place        
    def checkForHorizontalCollisions(self,app):
        self.right = self.cx + self.width/2
        self.left = self.cx - self.width/2
        
        prevLeft = self.left - self.marioCurrentXSpeed
        
        prevRight = self.right - self.marioCurrentXSpeed
        
        for platform in app.platforms:
            left= platform['worldX']
            right = platform['worldX'] + platform['width']
            if (self.left <= right <= prevLeft and 
                (platform['worldY'] <= self.top <= platform['worldY'] + platform['height'] or 
                 platform['worldY'] <= self.bottom <= platform['worldY'] + platform['height'])):
                self.cx = right + self.width/2
            if (prevRight <= left <= self.right and 
                (platform['worldY'] <= self.top <= platform['worldY'] + platform['height'] or 
                 platform['worldY'] <= self.bottom <= platform['worldY'] + platform['height'])):
                self.cx = left - self.width/2
               
        if self.lastHit != None:
                if app.counter - self.lastHit < 120:
                    return
                
        for goomba in app.curGoombas:
            overLapX = max(self.left,goomba.left) < min(self.right, goomba.right)
            overLapY = max(self.top,goomba.top) < min(self.bottom,goomba.bottom)
            if overLapX and overLapY:
                if self.vertVelocity > 0 and abs(self.bottom - goomba.top) < 20:
                    continue # I will let Mario squash the goomba
                self.health -= 10
                self.lastHit = app.counter
                if self. health <= 0:
                    app.marioDead = True
                self.losingHealthSound.play(restart = True)
                        
    def marioDeath(self,app):
        if self.health <= 0:
            app.gameStart = False
            app.gameOver = True
            app.overWorldTheme.pause()
                        
                
        
            
        
    
    def onSprintReleaseDecel(self,app):  
        if app.keyReleased == 's':
            if app.counter - app.initialCount < 10:
                pass
            elif self.marioCurrentXSpeed > self.maxWalkingSpeed:
                self.marioCurrentXSpeed -= self.onReleaseDecel
            elif self.marioCurrentXSpeed < -self.maxWalkingSpeed:
                self.marioCurrentXSpeed += self.onReleaseDecel
            else:
                app.keyReleased = None
                    
    def onHorizontalKeyReleaseDecel(self,app):
        if app.keyReleased == 'right':
            if self.marioCurrentXSpeed > 0:
                self.marioCurrentXSpeed -= self.onReleaseDecel
            else:
                app.keyReleased = None
        if app.keyReleased == 'left':
            if self.marioCurrentXSpeed < 0:
                self.marioCurrentXSpeed += self.onReleaseDecel
            else:
                app.keyReleased = None
    
    
    # this happens when the space bar is pressed
    def hardFall(self,app):
        self.vertVelocity += 1
        self.hardFall = True
        
        
    def squashGoombas(self,app):
        if self.vertVelocity <= 0:
            return
        
        prevBottom = self.bottom - self.vertVelocity
        for goomba in app.curGoombas:
            if (prevBottom <= goomba.top + 10 <= self.bottom and
                max(self.left,goomba.left) < min(self.right,goomba.right)):
                goomba.sprite = goomba.deadSprite
                self.cy = goomba.top - goomba.height/2
                Mario.jumpOnGoomba(app.mario,app)
                app.goombas.remove(goomba)
                self.goombasSquashed +=1
                
                Mario.jumpOnGoomba(app.mario,app)
                
    def marioWin(self,app):
        if app.finishLine.left <= self.cx <= app.finishLine.right:
            app.gameOver = True
            app.gameStart = False
            app.overWorldTheme.pause()
                
            
class finishLine:
    def __init__(self,app):
        self.color = 'gold'
        self.opacity = 75
        self.left = app.world.width - 100
        self.top = 0
        self.width = 100
        self.height = app.height
        self.right = self.left + self.width
        self.bottom = self.top + self.height
        
    def moveFinishLine(self,app):
        # if app.offSetX < app.world.width - app.width:
        self.left -= app.mario.marioCurrentXSpeed
        self.right = self.left + self.width
    
        

    
    
def redrawAll(app):
    
    if app.gameStart:
        
        cx = app.title[0] - app.offSetX
        cy = app.title[1]
        drawImage(app.titleImage,cx,cy,align = 'center')
        
        drawRect(0,365,app.world.width,35, fill = 'brown')
        
            
        
        imageWidth, imageHeight = getImageSize(app.cloud)
        for cloud in app.clouds:
            cx = cloud['worldX'] - app.offSetX
            cy = cloud['worldY']
            if -100 <= cx <= app.width+200:
                drawImage(app.cloud,cx,cy,width = imageWidth*0.1, height = imageHeight * 0.1,align = 'center')
            
        
        floatingPlats.drawFloatingPlats(app.floatingPlats,app)
        
        drawLabel(f'Goombas squashed: {app.mario.goombasSquashed}', app.width-100,50,font = 'orbitron', fill = 'white', bold = True)
        drawLabel(f'Health: {app.mario.health}', app.width-100, 75, font = 'orbitron', fill = 'white', bold = True)
        
        for goomba in app.curGoombas:
            Goomba.drawGoomba(goomba)
        drawImage(app.mario.sprite,app.mario.cx,app.mario.cy,width = app.mario.width,height = app.mario.height,align = 'center')
        
        drawRect(app.finishLine.left,app.finishLine.top,app.finishLine.width,app.finishLine.height,opacity = app.finishLine.opacity, fill = app.finishLine.color)
    elif app.instructionsScreen:
        drawLabel("This is inspired by the game Super Mario Brothers,",app.width/2,100,align = 'center',fill = 'white')
        drawLabel("however, it is not exactly the same in all of it's likeness",app.width/2,115,align = 'center',fill = 'white')
        drawLabel("Instead, this is a kind of mini-game",app.width/2,130,align = 'center',fill = 'white')
        drawLabel("where your goal is to stomp as many goombas as possible without dying",app.width/2,145,align = 'center',fill = 'white')
        drawLabel("Make sure to use the arrow keys to move left, right, and up",app.width/2,160,align = 'center',fill = 'white')
        drawLabel("Also, if you want to do a hard drop on a goomba, hold the space keys",app.width/2,175,align = 'center',fill = 'white')
        drawLabel("You may also hold the 's' key to sprint!",app.width/2,190,align = 'center',fill = 'white')
        drawLabel("Have fun!!!",app.width/2,205,align = 'center')
        drawRect(25,310,350,25,fill = 'black')
        drawLabel('Press here to return to the start screen',app.cx,app.cy+125,align = 'center', fill = 'white', size = 20)
        
    elif app.gameOver:
        drawLabel(f"You finished with {app.mario.goombasSquashed} goombas squashed!",app.width/2,app.height/2, fill = 'white',font = 'orbitron', size = 20)
        drawRect(125,288,350,22,fill = 'cornflowerblue')
        drawLabel('Press here to play again',app.width/2,app.height/2+100,align = 'center', fill = 'white', size = 20)
        
    
    elif app.startScreen:
        drawImage(app.titleImage,app.cx,app.cy,align = 'center')
        drawRect(app.cx,app.cy+75,app.imageWidth,25,align = 'center',fill = 'black')
        drawLabel('Press Start to begin!',app.cx,app.cy+75,align = 'center', fill = 'white', size = 20)
        drawRect(app.cx,app.cy+125,240,25,align = 'center',fill = 'black')
        drawLabel('Press here for instructions!',app.cx,app.cy+125,align = 'center', fill = 'white', size = 20)
def main():
    runApp()
main() 
