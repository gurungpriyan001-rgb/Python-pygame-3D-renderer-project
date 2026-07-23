import pygame, sys, math

pygame.init()

w, h = 800, 800
cx, cy = w//2, h//2

window = pygame.display.set_mode( (w, h) )

clock = pygame.time.Clock()


#

def rotated2D(pos, rad):

    x, y = pos
    s, c = math.sin(rad), math.cos(rad)
    return x * c - y * s, x * s + y * c

class camera():

    def __init__(self, pos=(0,0,0), rot=(0,0)):

        self.pos = list(pos)
        self.rot = list(rot)

    def update(self, k, dt):

        s = dt * 10

        if k[pygame.K_q]: self.pos[1] -= s
        if k[pygame.K_e]: self.pos[1] += s

        #x, y = s * math.sin( self.rot[1] ), s * math.cos( self.rot[0] )

        # if k[pygame.K_w]: self.pos[0] += y; self.pos[2] += y

        # if k[pygame.K_s]: self.pos[0] -= x; self.pos[2] -= y

        # if k[pygame.K_a]: self.pos[0] -= y; self.pos[2] += x

        # if k[pygame.K_d]: self.pos[0] += y; self.pos[2] -= x

        #Reworked movement

        # Get forward direction based on both yaw and pitch
        yaw = self.rot[1] # this is the rotation based about your y axis, turning your head sideways and such
        pitch = self.rot[0] # this is the rotation based about your x axis, turning your head upwards and down
        
        # Forward directions in 3D space
        forward_x = math.sin(yaw) * 1
        forward_z = math.cos(yaw) * 1

        # when yaw = 0 or when your rotation hasnt changed / = 0 then this means forwardZ will be 1 * 0
        # and forward X will be 0 since sin(0) = 0
        # therefore when we press W forward Z will carry us forward but forward X wont move us sideways
        
        # Right directions (perpendicular to forward, in horizontal plane)

        right_x = math.cos(yaw)
        right_z = -math.sin(yaw)
        
        # W and S: move forward or backward
        if k[pygame.K_w]: 
            self.pos[0] += forward_x * s
            self.pos[2] += forward_z * s
            
        if k[pygame.K_s]: 
            self.pos[0] -= forward_x * s
            self.pos[2] -= forward_z * s
        
        # A and D: move left or right
        if k[pygame.K_a]: 
            self.pos[0] -= right_x * s
            self.pos[2] -= right_z * s
            
        if k[pygame.K_d]: 
            self.pos[0] += right_x * s
            self.pos[2] += right_z * s

        #

        rotMagnitude = 0.002

        if k[pygame.K_UP]: self.rot[0] -= rotMagnitude

        if k[pygame.K_DOWN]: self.rot[0] += rotMagnitude

        if k[pygame.K_LEFT]: self.rot[1] -= rotMagnitude

        if k[pygame.K_RIGHT]: self.rot[1] += rotMagnitude

class cube():

    verts = (-1,-1,-1), (1,-1,-1), (1,1,-1), (-1, 1, -1), (-1,-1,1), (1, -1, 1), (1,1,1), (-1,1,1)

    edges = (0,1), (1,2), (2,3), (3,0), (4, 5), (5,6), (6,7), (7,4), (0,4), (1,5), (2,6), (3,7)

    faces = (0,1,2,3), (4,5,6,7), (0,1,5,3), (2,3,7,6), (0, 3, 7, 4), (1,2,5,6)

    colors = (255,255,255), (255,255,255), (255,255,255), (255,255,255), (255,255,255), (255,255,255)

    def __init__(self, pos=(0,0,0)):

        x,y,z = pos

        self.verts = [ (x + X/2, y + Y/2, z + Z/2) for X,Y,Z in self.verts ]

cam = camera( (0,0,-5) )

cubes = [

    cube( (0,0,0) ),
    cube( (-5,0,0) ),
    cube( (5,0,0) )

]

running = True

while running:

    dt = clock.tick()/1000

    for i in pygame.event.get():

        if i.type == pygame.QUIT:

            running = False

    window.fill( (0,0,0) )

    for i in cubes:

        vertlist = []
        screencoords = []

        for x,y,z in i.verts:

            #z += 5

            x -= cam.pos[0]
            y -= cam.pos[1]
            z -= cam.pos[2]

            x, z = rotated2D( (x, z), cam.rot[1] )
            y, z = rotated2D( (y, z), cam.rot[0] )

            vertlist += [ (x,y,z) ]

            f = 400/z

            x, y = x*f, y*f

            screencoords += [ (cx + int(x), cy + int(y) ) ]

        facelist = []
        colorlist = []
        depth = []

        for f in range( len( i.faces) ):

            face = i.faces[f]
            onscreen = False

            for z in face:

                x, y = screencoords[z]

                if vertlist[1][2] >0 and x > 0 and x < w and y > 0 and y < h:

                    onscreen = True
                    break

            if onscreen == True:

                coords = [ screencoords[i] for i in face ]

                facelist += [coords]
                colorlist += [i.colors[f]]
                
                depth += [ sum( sum(vertlist[j][i] for j in face) ** 2 for i in range(3) ) ]

        order = sorted( range ( len(facelist) ), key= lambda i:depth[i], reverse=1 )

        for o in order:

            try: 
                
                #pygame.draw.polygon(window, colorlist[i], facelist[i])

                #draw faces

                for edge in i.edges:
                    v1, v2 = edge
                    coord1 = screencoords[v1]
                    coord2 = screencoords[v2]
                    
                    if coord1 is not None and coord2 is not None:
                        x1, y1 = coord1
                        x2, y2 = coord2
                        
                        if (0 <= x1 < w and 0 <= y1 < h) or (0 <= x2 < w and 0 <= y2 < h):
                            pygame.draw.line(window, (255,255,255), (x1, y1), (x2, y2), 1)

                #draw edges

                for coord in screencoords:
                    if coord is not None:
                        x, y = coord
                        if 0 <= x < w and 0 <= y < h:
                            pygame.draw.circle(window, (255,255,255), (x, y), 3)

                #draw vertices

            except: pass

    k = pygame.key.get_pressed()

    cam.update(k, dt)

    pygame.display.update()

    pygame.display.flip()

#