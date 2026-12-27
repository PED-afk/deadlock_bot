


import discord
from discord.ext import commands

class PageButton(discord.ui.View):
    def __init__(self, bot, ctx, name, page, pageRange:list[int], command:str="playlist"):
        super().__init__(timeout=60)
        self.bot=bot
        self.ctx=ctx
        self.author=ctx.author
        self.name=name
        self.page=page
        self.command=command
        self.pRange=pageRange

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id!=self.author.id:
            await interaction.response.send_message("You can't use these buttons.",ephemeral=True)
            return False
        return True

    @discord.ui.button(label="Prev page", style=discord.ButtonStyle.grey)
    async def button1(self, interaction: discord.Interaction, button: discord.ui.Button):
        nextPageNum=self.page-1
        cmd=self.ctx.bot.get_command(self.command)
        if nextPageNum<self.pRange[0]:
            self.bot.logger.printLog("debug","page lower limit reached message")
            await interaction.response.send_message("This is the first page. Beyond this point there are no secrets.",delete_after=10)
            return
        await interaction.response.defer()
        await interaction.message.delete()
        await self.ctx.invoke(cmd,name=self.name,page=nextPageNum)
        self.bot.logger.printLog("debug","prev page")

    @discord.ui.button(label="Next page", style=discord.ButtonStyle.grey)
    async def button2(self, interaction: discord.Interaction, button: discord.ui.Button):
        nextPageNum=self.page+1
        if nextPageNum>self.pRange[1]:
            self.bot.logger.printLog("debug","page upper limit reached message")
            await interaction.response.send_message("This is the last page. No point going further.",delete_after=10)
            return
        await interaction.response.defer()
        await interaction.message.delete()
        cmd=self.ctx.bot.get_command(self.command)
        await self.ctx.invoke(cmd,name=self.name,page=nextPageNum)
        self.bot.logger.printLog("debug","next page")


