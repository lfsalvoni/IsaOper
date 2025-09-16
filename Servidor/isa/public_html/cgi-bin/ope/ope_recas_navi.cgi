#!C:\perl\bin\perl.exe
##############################################################################
# Programa Principal
##############################################################################
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Ope::Config;
use Ope::Operacion;
use Ope::Cliente;
use Ope::Documento;
use Std::HTMLObject;
use Tango::Factura;
use Tango::NC;
use JSON;

my $conexionbd = Std::BD->conecto(); 

my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();
my @errores_empresa;

my $id_programa="abm-recasnavi";
my $permisos = Seg::Permisos->new($conexionbd->conexion(),$usuario,$id_programa);

my $param 				= Std::Parametros->new();
my $action				= $param->getparam("action");

$Std::Config::debugging_digikol->ShowOnDebug('Accion  -> ' . $action);	
# -- --------------------------------------
# -- Obtengo los parametros de la pantalla
# -- --------------------------------------
my $forminput	= Std::Forms->new();
my $txt_errores = "";

if (!($action))
	{$action = "alta";}
&PresentoPantalla($action, $txt_errores);
	
exit 1;


sub PresentoPantalla{
	my $action 			= shift;
	my $txt_errores 	= shift;
	my $p_listado		= shift;

    ##my $cgi = CGI->new(); 

	#===== ARMO FORMULARIO  
	my $pantalla = "";
	# -- --------------------------------------
	# --  Cargo objetos
	# -- --------------------------------------
	
		
	my $camposform;
		
	if ($action eq "alta")
		{			
		
		    
			if ($param->getparam("jqueryDialogMsg")){
				my $script_msg = $Std::Config::script_dialog_show_msg;

				##$pantalla .= $script_msg;
			}
			
			my $tempform = Std::Template->new();
			my $validaciones="";
			
			$tempform->setruta($Ope::Config::recas_navi);
			$tempform->setheaderhtml(0);
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','nro_ext_ope');
			$campoaux->setproperty('value','');
			my $atributos=undef;
			$atributos->{'size'}='6';
			$atributos->{'maxlength'}='6';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('validacion','uppercase');
			$campoaux->setproperty('nulos','N');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'nro_ext_ope'}	= $campoaux->gethtml();

			$camposform->{'usuario'}	= $usuario->getProperty('id_usuario');

			my $v_combo_buque 		= Std::ComboTabla->new($conexionbd->conexion(),'buque', "isa_buques where tipo_buque = 'CRU'" , 'id_buque', 'nombre', $forminput->getfield('buque'),'','');
			$camposform->{'buque'}	= $v_combo_buque->gethtml('N');
				
			##my $v_combo_country 	= &ArmoComboPais();
			##$camposform->{'pais'}	=  $v_combo_country->gethtml();
			
			my $v_combo_puerto 		= &ArmoComboPuerto();
			$camposform->{'puerto'}	=  $v_combo_puerto->gethtml();

			$camposform->{'TXT_ERRORES'}    = "";
			if ($param->getparam("jqueryDialogMsg")){
				$camposform->{'TXT_ERRORES'}	= $param->getparam("jqueryDialogMsg");
			}
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','eta');
			$campoaux->setproperty('value',$forminput->getfield('eta'));
			my $atributos=undef;
			$atributos->{'size'}='16';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'eta'}	= $campoaux->gethtml();
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','etd');
			$campoaux->setproperty('value',$forminput->getfield('etd'));
			my $atributos=undef;
			$atributos->{'size'}='16';
			$campoaux->setproperty('atributos',$atributos);
			$campoaux->setproperty('nulos','S');
			$validaciones.= $campoaux->getvalidacionsubmit();
			$camposform->{'etd'}	= $campoaux->gethtml();

			$camposform->{'action_form'}	= '/cgi-bin/ope/ope_recas_navi.cgi?action=insert_reca';
		
			my $campoaux = Std::HTMLObject->new();
			$camposform->{'validaciones'}	= $campoaux->IncluyoValidaciones($validaciones, 'SUBMIT');
			
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','submit');
			$campoaux->setproperty('name','boton');
			$campoaux->setproperty('value','Crear');
			$camposform->{'boton'} 	= $campoaux->gethtml();
			
			$tempform->setcampos($camposform);
			$pantalla = $tempform->parsear();
			
			my $query      = Std::Query->new($conexionbd->conexion());

			my $sql_query_grilla = "
									SELECT
										nro_ext_ope as 'Nro de Recalada' , name as 'Crucero', 
										port as 'Puerto',  id_reca, nro_ext_ope,
										id_buque, eta, etd, country, port,
										FORMAT(eta, 'dd-MM-yyyy') AS 'ETA (dd-mm-aaaa)',
    									FORMAT(etd, 'dd-MM-yyyy') AS 'ETD (dd-mm-aaaa)'
									FROM
									nav_recas_navi
									order by id_reca desc



								";
			my $columnas = ["Nro de Recalada", "Crucero", "Puerto", "ETA (dd-mm-aaaa)", "ETD (dd-mm-aaaa)"];
			my $width = "70";
			my $entries = "25";
			my $id_table = "isa";
			my $ordering = "false";

			my $campo_extra = {
				column_name => 'acciones',              
				actions => '<button class="delete_button" data-url="/cgi-bin/ope/ope_recas_navi.cgi?action=borrar_reca&id_reca=key_field1&nro_ext_ope=key_field2" title="Eliminar recalada">
				<i class="fa fa-trash" style="color: #2C3E50 ; font-size: 12;"></i>
				</button>
				<button class="edit_button" 
					data-id_reca="key_field1"
					data-nro_ext_ope="key_field2"
					data-id_buque="key_field3"
					data-port="key_field5"
					data-eta="key_field6"
					data-etd="key_field7"
					title="Editar recalada">
				<i class="fa fa-pencil" style="color: #2C3E50 ; font-size: 12;"></i>
				</button>',      						
   				key_field1 => 'id_reca',   
   				key_field2 => 'nro_ext_ope',   
   				key_field3 => 'id_buque',   
   				key_field5 => 'port',   
   				key_field6 => 'eta',   
   				key_field7 => 'etd'
			};

			my $html_table = $query->generate_html_table_with_extra_fields($sql_query_grilla, $columnas, $width, $entries, $ordering, $id_table, $campo_extra);

			$pantalla .= $html_table;
			
			if ($param->getparam("jqueryDialogMsg")){
				my $script_msg = $Std::Config::script_dialog_show_msg_ok;

				##$pantalla .= $script_msg;
			}
				
		} elsif ($action eq "insert_reca") {	
					
			my $nro_ext_ope	= $forminput->getfield('nro_ext_ope');
			my $buque_name	= $forminput->getfield('buque_name');
			my $id_buque	= $forminput->getfield('buque');
			my $pais		= $forminput->getfield('pais');
			my $puerto		= $forminput->getfield('puerto');
			my $eta			= $forminput->getfield('eta');
			my $etd			= $forminput->getfield('etd');
			my $usuario		= $forminput->getfield('usuario');

			my $existe_reca = &existeReca($nro_ext_ope);

			if ($existe_reca){
				$txt_errores .= "Error: Ya existe la recalada ".$nro_ext_ope."."; 
			}else{

				my $query      	= Std::Query->new($conexionbd->conexion());
							
				my $queryst="
							SELECT IDENT_CURRENT('dbo.nav_recas_navi') + IDENT_INCR('dbo.nav_recas_navi') AS NextID
							";
				my $query_rec = $query->queryrecord($queryst);
				my $id_reca = $query_rec->{'NextID'};	

				### PREPARO EL LLAMADO AL WEB SERVICE
				my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
				my $client = REST::Client->new();

				my $usuario_web_aux = Cmp::Usuarios_Web->new();

				$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey(7)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
				$client->setHost($usuario_web_aux->setWebService(7));

				my $parametros ='nro_ext_ope=' 	. $nro_ext_ope .
								'&buque_name=' 	. $buque_name . 
								'&pais=' 	. $pais . 
								'&puerto=' 	. $puerto . 
								'&id_reca=' . $id_reca . 
								'&eta=' 	. convert_date_to_iso($eta) . 
								'&etd=' 	. convert_date_to_iso($etd);
				
				
				$client->POST('/isa_api/AltaReca', $parametros, $headers);
				##use Data::Dumper;

				##print "Respuesta Completa: ";
				##	print Dumper($client->responseContent());
				##	print "<hr>";
				my $response = &from_json($client->responseContent());
				
				if ($response->{'estado'} eq "error")
				{
					$txt_errores .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">Se produjo un error al dar de alta la recalada en la web de proveedores. Contactese con Desarrollo.<br><br></span>";
		
				}

				if ($txt_errores eq ''){
					my $resultado_alta = &altaReca($nro_ext_ope, $buque_name, $id_buque, $pais, $puerto, $eta, $etd, $usuario);
					if ($resultado_alta eq "") { 
							my $mensaje_ok = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">La reca ".$nro_ext_ope." se cargo correctamente.<br><br></span>";
							$txt_errores .= $mensaje_ok; 			
					
						}else{
						my $mensaje_err = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">Se produjo un error. Pasarle a desarrollo esta info:  <br>" . $resultado_alta."<br><br></span>";
							$txt_errores .= $mensaje_err; 
							
						}
				}
								
			}

			my $dialogMessage = $txt_errores; 
			$dialogMessage =~ s/"/\\"/g;
			my $script = $Std::Config::script_dialog_redirect;
			$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; 
			$pantalla .= $script;
		} elsif ($action eq "borrar_reca") {
			
			my $id_reca		= $param->getparam("id_reca");
			my $nro_ext_ope	= $param->getparam("nro_ext_ope");
			
			### PREPARO EL LLAMADO AL WEB SERVICE
			my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
			my $client = REST::Client->new();
			my $usuario_web_aux = Cmp::Usuarios_Web->new();
			$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey(7)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
			$client->setHost($usuario_web_aux->setWebService(7));
			my $parametros ='nro_ext_ope=' 	. $nro_ext_ope;
			
			
			$client->POST('/isa_api/BorrarReca', $parametros, $headers);
			use Data::Dumper;
			##print "Respuesta Completa: ";
			##	print Dumper($client->responseContent());
			##	print "<hr>";
			my $response = &from_json($client->responseContent());
			
			if ($response->{'estado'} eq "error")
			{
				$txt_errores .= "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">Se produjo un error al borrar la recalada en la web de proveedores. Avisar a Desarrollo.<br><br></span>";
					
			}

			if ($txt_errores eq ''){
				my $queryst;
				
				$queryst.="delete nav_recas_navi where id_reca = '".$id_reca."'	";

				my $query      	 = Std::Query->new($conexionbd->conexion());
				my $result = $query->ejecuta($queryst);

				if ($result eq "") { 
					my $mensaje_ok = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">Se ha eliminado la recalada ".$nro_ext_ope.".<br><br></span>";
					$txt_errores .= $mensaje_ok; 			
					
				}else{
					my $mensaje_err = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">Se produjo un error. Pasarle a desarrollo esta info:  <br>" . $result."<br><br></span>";
					$txt_errores .= $mensaje_err; 
				}
			}

			my $dialogMessage = $txt_errores; 
			$dialogMessage =~ s/"/\\"/g;
			my $script = $Std::Config::script_dialog_redirect;
			$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; 
			$pantalla .= $script;
		
		} elsif ($action eq "update_reca") {
			
			my $nro_ext_ope	= $forminput->getfield('nro_ext_ope');
			my $buque_name	= $forminput->getfield('buque_name');
			my $id_buque	= $forminput->getfield('buque');
			my $pais		= $forminput->getfield('pais');
			my $puerto		= $forminput->getfield('puerto');
			my $eta			= $forminput->getfield('eta');
			my $etd			= $forminput->getfield('etd');
			my $usuario		= $forminput->getfield('usuario');
			my $id_reca		= $forminput->getfield('id_reca');
			
			my $queryst;

			### PREPARO EL LLAMADO AL WEB SERVICE
			my $headers = {'Content-type' => 'application/x-www-form-urlencoded'};
			my $client = REST::Client->new();

			my $usuario_web_aux = Cmp::Usuarios_Web->new();

			$client->addHeader('X-ISA-API-KEY', $usuario_web_aux->setApiKey(7)); #### IMPORTANTE YA QUE ESTO ES LA CLAVE QUE AUTENTICA
			$client->setHost($usuario_web_aux->setWebService(7));

			my $parametros ='nro_ext_ope=' 	. $nro_ext_ope .
							'&buque_name=' 	. $buque_name . 
							'&pais=' 	. $pais . 
							'&puerto=' 	. $puerto . 
							'&eta=' 	. convert_date_to_iso($eta) . 
							'&etd=' 	. convert_date_to_iso($etd);
			
			
			$client->POST('/isa_api/ActualizarReca', $parametros, $headers);
			
			##use Data::Dumper;

			#print "Respuesta Completa: ";
			##	print Dumper($client->responseContent());
				##	print "<hr>";
			my $response = &from_json($client->responseContent());

			if ($response->{'estado'} eq "error")
			{
				$txt_errores  = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">Se produjo un error al actualizar la Recalada en la web de proveedores. Contacte a desarrollo.<br><br></span>";

			}

			if ($txt_errores eq ''){

				$queryst.="UPDATE nav_recas_navi 
							SET name = '".$buque_name."'
								,port = '".$puerto."'
								,nro_ext_ope = '".$nro_ext_ope."'
								,eta = CONVERT(datetime, '". convert_date_to_iso($eta) ."', 121)
								,etd = CONVERT(datetime, '". convert_date_to_iso($etd) ."', 121)
								,id_buque = '".$id_buque."'
								,usuario_modif = '".$usuario."'
								,fecha_modif = GETDATE()
							WHERE id_reca = '".$id_reca."'
					";

				my $query      	 = Std::Query->new($conexionbd->conexion());
				my $result = $query->ejecuta($queryst);

				if ($result eq "" ) { ##and !$response->{'estado'} eq "error"
					my $mensaje_ok = "<span class=\"" . $Std::Theme::EstiloTextoVerde . "\">Se ha actualizado la recalada ".$nro_ext_ope.".<br><br></span>";
					$txt_errores .= $mensaje_ok; 			
					
				}else{
					my $mensaje_err = "<span class=\"" . $Std::Theme::EstiloTextoRojo . "\">Se produjo un error. Pasarle a desarrollo esta info:  <br>" . $result."<br><br></span>";
					$txt_errores .= $mensaje_err;##.$mensaje_ws; 

				}
			}

			my $dialogMessage = $txt_errores; 
			$dialogMessage =~ s/"/\\"/g;
			my $script = $Std::Config::script_dialog_redirect;
			$script =~ s/\{\{dialogMessage\}\}/$dialogMessage/sg; 
			$pantalla .= $script;
		
		}
		
		else { 
			$pantalla = "Acción Inválida";
		}
	
	 #===== ARMO PANTALLA

	 my $mensaje = Seg::Mensaje->new($conexionbd->conexion());
    $mensaje->setusuario($usuario);
   	$mensaje->settitulo('Recaladas de Navijet');
   	$mensaje->setcuerpo($pantalla);
   	$mensaje->mostrar();
    
  return 1;
}

sub altaReca(){
				
	my $nro_ext_ope	= shift;
	my $buque_name	= shift;
	my $id_buque	= shift;
	my $pais		= shift;
	my $puerto		= shift;
	my $eta			= shift;
	my $etd			= shift;
	my $usuario		= shift;

	my $queryst;
	
	$queryst.="INSERT INTO nav_recas_navi
		(	[name]
           ,[country]
           ,[port]
           ,[nro_ext_ope]
           ,[eta]
           ,[etd]
           ,[id_buque]
           ,[usuario_alta]
           ,[usuario_modif]
		   )
	VALUES
		('".$buque_name."'
		,'".$pais."'
		,'".$puerto."'
		,'".$nro_ext_ope."'
		,CONVERT(datetime, '". convert_date_to_iso($eta) ."', 121)
		,CONVERT(datetime, '". convert_date_to_iso($etd) ."', 121)
		,'".$id_buque."'
		,'".$usuario."'
		,'".$usuario."'
		) ";

	my $query      	 = Std::Query->new($conexionbd->conexion());
	my $result = $query->ejecuta($queryst);
	return $result;
}

sub existeReca(){
	my $nro_ext_ope = shift;
	my $query      	= Std::Query->new($conexionbd->conexion());
				
	my $queryst="
				SELECT nro_ext_ope from nav_recas_navi
									WHERE nro_ext_ope = '" . $nro_ext_ope . "' 
							";
	my $query_rec = $query->queryrecord($queryst);
	my $nro_ext_ope = $query_rec->{'nro_ext_ope'};		

	return $nro_ext_ope;	

}

sub ArmoComboPais {

	my $combotipo= Std::ComboOpciones->new('pais','','');
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('AR','ARGENTINA');
	$combotipo->addopcion('UY','URUGUAY');
	
	return $combotipo;
}

sub ArmoComboPuerto {

	my $combotipo= Std::ComboOpciones->new('puerto','','');
	
	my $operacionaux	= Ope::Operacion->new($conexionbd->conexion());

	$combotipo->addopcion('','');
	$combotipo->addopcion('BUENOS AIRES','BUENOS AIRES');
	$combotipo->addopcion('PUERTO MADRYN','PUERTO MADRYN');
	$combotipo->addopcion('USHUAIA','USHUAIA');
	$combotipo->addopcion('MONTEVIDEO','MONTEVIDEO');
	$combotipo->addopcion('PUNTA DEL ESTE','PUNTA DEL ESTE');
	$combotipo->addopcion('CAMARONES','CAMARONES');
	$combotipo->addopcion('PUERTO DESEADO','PUERTO DESEADO');
	$combotipo->addopcion('COMODORO RIVADAVIA','COMODORO RIVADAVIA');
	$combotipo->addopcion('ISLA DE LOS ESTADO','ISLA DE LOS ESTADO');
	$combotipo->addopcion('RIO GRANDE','RIO GRANDE');

	return $combotipo;
}

sub convert_date_to_iso {
    my $fecha = shift;  # formato dd/mm/yyyy
    if ($fecha =~ m{^(\d{2})/(\d{2})/(\d{4})$}) {
        return "$3-$2-$1";
    }
    return $fecha;  
}